"""#904 — A HELD NOTICE ENDED BEFORE SENDING TASKS NOBODY (zero-DB unit tests).

Witnesses the pure decision rule and `derive_unreached` contract for #904
without starting a database, complementing the end-to-end DB witness
`test_sms_accept_is_dispatched_attack_r2.py::test_O3_a_HELD_notice_RESOLVED_before_it_sends_tasks_NOBODY`:

  * F1  an ordinary or high-need person whose only sendable leg was withdrawn
        unsent by an ended non-confession notice, and whose alternate channel
        was `no_endpoint` or `opted_out`, is tasked under `endpoint_suppressed`;
  * F2  a person who had NO sendable leg on ANY channel (genuine `no_endpoint`
        or `opted_out`, nothing withdrawn by the end) loses her follow-up;
  * F3  a confession (`harm_correction = true`) or a person whose other leg
        was attempted (`outcome_ambiguous` or a sealed resend withdrawn at the
        end) loses her `endpoint_suppressed` follow-up;
  * F4  an unknown suppression word alongside a withdrawn-unsent leg is
        silently skipped instead of raising `UnknownSuppressionReason` (named
        notice) or refusing the notice (campus sweep);
  * F5  `_obligation_survives` drifts from its single-row contract pinned by
        `test_withheld_reason_is_served.py`.

Fixtures are fictional (`rr-*` refs, fixed synthetic UUIDs, zero real data).
"""
import pathlib
import re
import sys
import unittest
from contextlib import nullcontext

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import restore_reach as rr  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000000904"
NOTICE_ID = "00000000-0000-4000-8000-000000000905"
OTHER_NOTICE_ID = "00000000-0000-4000-8000-000000000906"

_POLICY_ROWS = [
    ("channel_timeout_sms", {"minutes": 30}),
    ("channel_timeout_email", {"minutes": 60}),
    ("restore_reach_opens_at_timeout", {"immediate": True}),
    ("high_need_pages_at_timeout", {"immediate": True}),
]


class _FakeCursor:
    def __init__(self, *, aggregate_rows, high_need_by_notice):
        self._aggregate_rows = list(aggregate_rows)
        self._high_need_by_notice = high_need_by_notice
        self._last = []
        self.executed = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self.executed.append((sql, params))
        if "spine.current_tenant()" in sql:
            self._last = [(TENANT_ID,)]
        elif "FROM spine.send_policy" in sql:
            self._last = list(_POLICY_ROWS)
        elif "n.state = 'dispatch_expired'" in sql:
            self._last = []
        elif "GROUP BY d.notice_id, d.recipient_ref" in sql:
            self._last = list(self._aggregate_rows)
        elif "FROM spine.notices n" in sql and "impact_snapshots" in sql:
            nid = params["n"]
            self._last = [(ref, flag, True)
                          for ref, flag in self._high_need_by_notice[nid]]
        else:
            raise AssertionError(f"unexpected SQL in fake cursor: {sql}")

    def fetchone(self):
        return self._last[0] if self._last else None

    def fetchall(self):
        return list(self._last)


class _FakeConn:
    closed = False

    def __init__(self, *, aggregate_rows, high_need_by_notice):
        self.cur = _FakeCursor(aggregate_rows=aggregate_rows,
                               high_need_by_notice=high_need_by_notice)

    def cursor(self):
        return self.cur

    def transaction(self):
        return nullcontext()


def _agg_row(notice_id, member_ref, *, reached=False, any_closed=False,
             all_closed=False, any_dead=False, any_unknown=False,
             suppressions=None, unknown=None, live=False, no_phone=False,
             withdrawn_unsent=False):
    return (notice_id, member_ref, reached, any_closed, all_closed, any_dead,
            any_unknown, suppressions, unknown, live, no_phone,
            withdrawn_unsent)


class HeldNoticeEndedUnitTest(unittest.TestCase):
    # ── F1 · held notice ended before sending tasks nobody ───────────────
    def test_F1_held_notice_withdrawn_unsent_tasks_nobody_ordinary_or_high_need(
            self):
        """A person whose sendable leg was withdrawn unsent by the notice's end
        and whose other channel was `no_endpoint` or `opted_out` is untasked,
        whether ordinary or high-need."""
        conn = _FakeConn(
            aggregate_rows=[
                _agg_row(NOTICE_ID, "rr-ann",
                         suppressions=[
                             "held for quiet hours — notice resolved: never "
                             "sent — the power is back on",
                             "no_endpoint"],
                         withdrawn_unsent=True),
                _agg_row(NOTICE_ID, "rr-hal",
                         suppressions=[
                             "held for quiet hours — notice resolved: never "
                             "sent — the power is back on",
                             "no_endpoint"],
                         withdrawn_unsent=True),
                _agg_row(NOTICE_ID, "rr-cy",
                         suppressions=[
                             "held for quiet hours — notice expired: never "
                             "sent — the expiry passed",
                             "opted_out"],
                         withdrawn_unsent=True),
                _agg_row(NOTICE_ID, "rr-bo",
                         suppressions=[
                             "held for quiet hours — notice resolved: never "
                             "sent — the power is back on"],
                         withdrawn_unsent=True),
            ],
            high_need_by_notice={
                NOTICE_ID: [
                    ("rr-ann", False), ("rr-hal", True),
                    ("rr-cy", False), ("rr-bo", False),
                ],
            },
        )
        got = rr.derive_unreached(conn, tenant_id=TENANT_ID,
                                  notice_id=NOTICE_ID)
        self.assertEqual(got, [],
                         "a held notice ended before sending tasked someone "
                         "whose sendable leg was withdrawn unsent")

    # ── F2 · genuine no_endpoint / opted_out keeps protection ────────────
    def test_F2_genuine_no_sendable_leg_keeps_endpoint_suppressed_task(self):
        """A person with NO sendable leg on any channel (`withdrawn_unsent=False`)
        still opens `endpoint_suppressed`, even on the same notice alongside a
        neighbour whose sendable leg was withdrawn unsent."""
        conn = _FakeConn(
            aggregate_rows=[
                _agg_row(NOTICE_ID, "rr-ann",
                         suppressions=[
                             "held for quiet hours — notice resolved: never "
                             "sent — the power is back on",
                             "no_endpoint"],
                         withdrawn_unsent=True),
                _agg_row(NOTICE_ID, "rr-una",
                         suppressions=["no_endpoint"],
                         withdrawn_unsent=False),
                _agg_row(NOTICE_ID, "rr-duo",
                         suppressions=["opted_out"],
                         withdrawn_unsent=False),
            ],
            high_need_by_notice={
                NOTICE_ID: [
                    ("rr-ann", False), ("rr-una", True), ("rr-duo", False),
                ],
            },
        )
        got = rr.derive_unreached(conn, tenant_id=TENANT_ID,
                                  notice_id=NOTICE_ID)
        self.assertEqual(got, [
            {"notice_id": NOTICE_ID, "member_ref": "rr-una",
             "reason": "endpoint_suppressed", "high_need": True,
             "refused": None},
            {"notice_id": NOTICE_ID, "member_ref": "rr-duo",
             "reason": "endpoint_suppressed", "high_need": False,
             "refused": None},
        ])

    # ── F3 · SQL guards preserve confessions, attempts, and resends ──────
    def test_F3_sql_guards_confessions_attempts_and_resends_and_binds_params(
            self):
        """Verify the aggregate SQL emitted by `derive_unreached` has balanced
        parentheses, binds every `%(...)s` parameter, and guards the
        withdrawn-unsent predicate against confessions, live notices, sealed
        resends, sibling cancels, and attempted legs."""
        conn = _FakeConn(aggregate_rows=[], high_need_by_notice={})
        self.assertEqual(
            rr.derive_unreached(conn, tenant_id=TENANT_ID,
                                notice_id=NOTICE_ID), [])
        agg_calls = [(sql, params) for sql, params in conn.cur.executed
                     if "GROUP BY d.notice_id, d.recipient_ref" in sql]
        self.assertEqual(len(agg_calls), 1)
        sql, params = agg_calls[0]
        # Balanced parentheses across the whole query.
        depth = 0
        for ch in sql:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                self.assertGreaterEqual(depth, 0, "unmatched ')' in SQL")
        self.assertEqual(depth, 0, "unclosed '(' in SQL")
        # Every named placeholder in SQL exists in params.
        placeholders = set(re.findall(r"%\((\w+)\)s", sql))
        self.assertTrue(placeholders.issubset(params.keys()),
                        f"unbound SQL params: {placeholders - params.keys()}")
        # Exact predicates guarding confessions, attempts, resends, cancels.
        self.assertIn(
            f"(bool_or({rr._WITHDRAWN_UNSENT}) AND "
            f"bool_and({rr._NO_ATTEMPT_ROW}))",
            sql,
        )
        self.assertIn("NOT cn.harm_correction", rr._WITHDRAWN_UNSENT)
        self.assertIn("NOT cn.safety_adjacent", rr._WITHDRAWN_UNSENT)
        self.assertIn("cn.urgency IS NOT NULL", rr._WITHDRAWN_UNSENT)
        self.assertIn("NOT (cn.urgency = ANY(%(overrides)s))",
                      rr._WITHDRAWN_UNSENT)
        self.assertIn("cn.state IN ('notice_resolved', 'expired')",
                      rr._WITHDRAWN_UNSENT)
        self.assertIn("overrides", params)
        self.assertEqual(params["overrides"], sorted(rr.OVERRIDES_QUIET))
        self.assertIn(rr._WITHDRAWN_BY_ITS_END, rr._WITHDRAWN_UNSENT)
        self.assertIn("NOT " + rr._RESEND_SEALED, rr._WITHDRAWN_UNSENT)
        self.assertTrue(
            rr._NO_ATTEMPT_ROW.startswith("(d.state = 'endpoint_suppressed' "),
            rr._NO_ATTEMPT_ROW,
        )
        self.assertIn("NOT " + rr._RESEND_SEALED, rr._NO_ATTEMPT_ROW)
        self.assertIn("NOT " + rr._SIBLING_CANCELLED, rr._NO_ATTEMPT_ROW)

    # ── F4 · unknown suppression beside withdrawn leg STILL refuses ──────
    def test_F4_unknown_suppression_beside_withdrawn_leg_still_refuses(self):
        """An unknown suppression word beside `: never sent` must still raise
        on a named-notice call and refuse the notice on a campus sweep."""
        rows = [
            _agg_row(NOTICE_ID, "rr-ann",
                     suppressions=[
                         "held for quiet hours — notice resolved: never sent "
                         "— cleared",
                         "quarantined"],
                     withdrawn_unsent=True),
            _agg_row(OTHER_NOTICE_ID, "rr-clean",
                     suppressions=["no_endpoint"],
                     withdrawn_unsent=False),
        ]
        high = {
            NOTICE_ID: [("rr-ann", False)],
            OTHER_NOTICE_ID: [("rr-clean", False)],
        }
        named_conn = _FakeConn(aggregate_rows=[rows[0]],
                               high_need_by_notice=high)
        with self.assertRaises(rr.UnknownSuppressionReason) as caught:
            rr.derive_unreached(named_conn, tenant_id=TENANT_ID,
                                notice_id=NOTICE_ID)
        self.assertIn("quarantined", str(caught.exception))

        sweep_conn = _FakeConn(aggregate_rows=rows, high_need_by_notice=high)
        errors = []
        with self.assertLogs("packages.spine.notify.restore_reach", "ERROR"):
            swept = rr.derive_unreached(sweep_conn, tenant_id=TENANT_ID,
                                        errors=errors)
        self.assertEqual(errors, [{"notice_id": NOTICE_ID,
                                   "code": "unknown_suppression_reason"}])
        by_ref = {r["member_ref"]: r for r in swept}
        self.assertIsNotNone(by_ref["rr-ann"]["refused"])
        self.assertIsNone(by_ref["rr-ann"]["reason"])
        self.assertEqual(by_ref["rr-clean"]["reason"], "endpoint_suppressed")
        self.assertIsNone(by_ref["rr-clean"]["refused"])

    # ── F5 · pure helper truth table & `_obligation_survives` contract ───
    def test_F5_suppression_opens_task_truth_table_and_obligation_survives(
            self):
        """Every combination of `(survives, high_need, live, withdrawn_unsent)`
        and `_obligation_survives`'s single-row / mixed-row contract."""
        for survives in (False, True):
            for high_need in (False, True):
                for live in (False, True):
                    for withdrawn_unsent in (False, True):
                        want = (survives
                                and (high_need or not live)
                                and not withdrawn_unsent)
                        self.assertEqual(
                            rr._suppression_opens_task(
                                survives=survives, high_need=high_need,
                                live=live, withdrawn_unsent=withdrawn_unsent),
                            want,
                            (survives, high_need, live, withdrawn_unsent))
        self.assertTrue(rr._obligation_survives(["no_endpoint"], "rr-a"))
        self.assertTrue(rr._obligation_survives(["opted_out"], "rr-b"))
        self.assertFalse(rr._obligation_survives(["declaration_revoked"],
                                                 "rr-c"))
        self.assertFalse(rr._obligation_survives(
            ["notice resolved: never sent — done"], "rr-d"))
        self.assertFalse(rr._obligation_survives(
            ["cancelled: sms delivered first"], "rr-e"))
        self.assertTrue(rr._obligation_survives(
            ["declaration_revoked", "no_endpoint"], "rr-f"))
        with self.assertRaises(rr.UnknownSuppressionReason):
            rr._obligation_survives(
                ["notice resolved: never sent — done", "unruled_word"], "rr-g")

    # ── F6 · DD-045: quiet-holdable class only & disjoint from no-phone ──
    @staticmethod
    def _eval_sql_bool(expr, *, cn, d, params, resend_sealed=False):
        """Faithful 3-valued PostgreSQL boolean evaluator for the notice/row
        clauses inside `_WITHDRAWN_UNSENT` and `_NO_PHONE_AT_THE_SEND`."""
        def _not3(v):
            return None if v is None else (not v)

        def _and3(a, b):
            if a is False or b is False:
                return False
            if a is True and b is True:
                return True
            return None

        def _or3(a, b):
            if a is True or b is True:
                return True
            if a is False and b is False:
                return False
            return None

        def _eq_any(val, arr):
            if val is None:
                return None
            return val in arr

        def _like(val, pat):
            if val is None:
                return None
            regex = "^" + ".*".join(re.escape(p) for p in pat.split("%")) + "$"
            return re.match(regex, val) is not None

        text = expr.replace(rr._RESEND_SEALED,
                            "TRUE" if resend_sealed else "FALSE")
        tokens = re.findall(
            r"%\(\w+\)s|\(|\)|'[^']*'|<=|>=|<>|=|,|[A-Za-z_][A-Za-z0-9_.]*",
            text,
        )
        pos = 0

        def peek():
            return tokens[pos] if pos < len(tokens) else None

        def take(expected=None):
            nonlocal pos
            tok = tokens[pos]
            if expected is not None and tok != expected:
                raise AssertionError(f"expected {expected!r}, got {tok!r}")
            pos += 1
            return tok

        def parse_value():
            tok = take()
            if tok == "TRUE":
                return True
            if tok == "FALSE":
                return False
            if tok.startswith("'") and tok.endswith("'"):
                return tok[1:-1]
            if tok.startswith("%(") and tok.endswith(")s"):
                return params[tok[2:-2]]
            if tok == "coalesce":
                take("(")
                left = parse_value()
                take(",")
                right = parse_value()
                take(")")
                return right if left is None else left
            if tok.startswith("cn."):
                return cn[tok[3:]]
            if tok.startswith("d."):
                return d[tok[2:]]
            raise AssertionError(f"unsupported SQL value token: {tok!r}")

        def parse_atom():
            if peek() == "(":
                take("(")
                val = parse_or()
                take(")")
                return val
            left = parse_value()
            nxt = peek()
            if nxt == "IS":
                take("IS")
                if peek() == "NOT":
                    take("NOT")
                    take("NULL")
                    return left is not None
                take("NULL")
                return left is None
            if nxt == "NOT" and pos + 1 < len(tokens) and tokens[pos + 1] == "IN":
                take("NOT")
                take("IN")
                take("(")
                items = [parse_value()]
                while peek() == ",":
                    take(",")
                    items.append(parse_value())
                take(")")
                return None if left is None else (left not in items)
            if nxt == "IN":
                take("IN")
                take("(")
                items = [parse_value()]
                while peek() == ",":
                    take(",")
                    items.append(parse_value())
                take(")")
                return None if left is None else (left in items)
            if nxt == "LIKE":
                take("LIKE")
                return _like(left, parse_value())
            if nxt == "=":
                take("=")
                if peek() == "ANY":
                    take("ANY")
                    take("(")
                    arr = parse_value()
                    take(")")
                    return _eq_any(left, arr)
                right = parse_value()
                if left is None or right is None:
                    return None
                return left == right
            return left

        def parse_not():
            if peek() == "NOT":
                take("NOT")
                return _not3(parse_not())
            return parse_atom()

        def parse_and():
            val = parse_not()
            while peek() == "AND":
                take("AND")
                val = _and3(val, parse_not())
            return val

        def parse_or():
            val = parse_and()
            while peek() == "OR":
                take("OR")
                val = _or3(val, parse_and())
            return val

        result = parse_or()
        if pos != len(tokens):
            raise AssertionError(f"unparsed SQL tail: {tokens[pos:]}")
        return result

    def test_F6_dd045_quiet_holdable_class_only_and_disjoint_from_no_phone(
            self):
        """DD-045: `_WITHDRAWN_UNSENT` holds ONLY for quiet-hours-holdable
        ended notices (`not harm_correction`, `not safety_adjacent`,
        `urgency is not None` and not in `OVERRIDES_QUIET`, and `state` in
        `('notice_resolved', 'expired')`), and can NEVER hold on the same
        notice as `_NO_PHONE_AT_THE_SEND`."""
        params = {
            "overrides": sorted(rr.OVERRIDES_QUIET),
            "its_end": f"%{rr._ENDING_MARKS[0]}%",
        }
        withdrawn_email = {
            "channel": "email",
            "state": "endpoint_suppressed",
            "detail": "held for quiet hours — notice resolved: never sent "
                      "— cleared",
        }
        no_phone_sms = {
            "channel": "sms",
            "state": "endpoint_suppressed",
            "detail": "no_endpoint",
        }
        all_states = (
            "draft", "pending_approval", "approved", "withdrawn", "rejected",
            "dispatching", "notice_active", "dispatch_expired",
            "notice_resolved", "expired",
        )
        all_urgencies = (None, "routine", "elevated", "urgent", "critical")
        for harm in (False, True):
            for safety in (False, True):
                for urgency in all_urgencies:
                    for state in all_states:
                        cn = {
                            "harm_correction": harm,
                            "safety_adjacent": safety,
                            "urgency": urgency,
                            "state": state,
                        }
                        w = self._eval_sql_bool(
                            rr._WITHDRAWN_UNSENT, cn=cn, d=withdrawn_email,
                            params=params)
                        np = self._eval_sql_bool(
                            rr._NO_PHONE_AT_THE_SEND, cn=cn, d=no_phone_sms,
                            params=params)
                        want_w = (
                            not harm
                            and not safety
                            and urgency is not None
                            and urgency not in rr.OVERRIDES_QUIET
                            and state in ("notice_resolved", "expired")
                        )
                        self.assertIs(
                            w, want_w,
                            f"_WITHDRAWN_UNSENT mismatch for {cn}: got {w!r}")
                        # DD-045 disjointness: both predicates cannot hold for
                        # one notice.
                        self.assertFalse(
                            bool(w) and bool(np),
                            f"DD-045 violation: both _WITHDRAWN_UNSENT and "
                            f"_NO_PHONE_AT_THE_SEND held for {cn}")

        # Drive `derive_unreached` directly for each DD-045 boundary case on a
        # high-need person with no phone and a withdrawn email leg.
        boundary_cases = [
            # All 4 overriding classes -> MUST still be tasked!
            ({"harm_correction": False, "safety_adjacent": False,
              "urgency": "elevated", "state": "notice_resolved"}, True),
            ({"harm_correction": False, "safety_adjacent": False,
              "urgency": "urgent", "state": "notice_resolved"}, True),
            ({"harm_correction": False, "safety_adjacent": False,
              "urgency": "critical", "state": "notice_resolved"}, True),
            ({"harm_correction": False, "safety_adjacent": True,
              "urgency": "routine", "state": "notice_resolved"}, True),
            # Unclassified urgency (NULL) -> MUST still be tasked!
            ({"harm_correction": False, "safety_adjacent": False,
              "urgency": None, "state": "notice_resolved"}, True),
            # Pre-dispatch states -> MUST still be tasked!
            ({"harm_correction": False, "safety_adjacent": False,
              "urgency": "routine", "state": "draft"}, True),
            ({"harm_correction": False, "safety_adjacent": False,
              "urgency": "routine", "state": "pending_approval"}, True),
            ({"harm_correction": False, "safety_adjacent": False,
              "urgency": "routine", "state": "approved"}, True),
            ({"harm_correction": False, "safety_adjacent": False,
              "urgency": "routine", "state": "withdrawn"}, True),
            ({"harm_correction": False, "safety_adjacent": False,
              "urgency": "routine", "state": "rejected"}, True),
            # Positive controls (#904 / O3): routine ended -> NOBODY tasked!
            ({"harm_correction": False, "safety_adjacent": False,
              "urgency": "routine", "state": "notice_resolved"}, False),
            ({"harm_correction": False, "safety_adjacent": False,
              "urgency": "routine", "state": "expired"}, False),
        ]
        for cn, expect_task in boundary_cases:
            with self.subTest(cn=cn):
                w = bool(self._eval_sql_bool(
                    rr._WITHDRAWN_UNSENT, cn=cn, d=withdrawn_email,
                    params=params))
                np = bool(self._eval_sql_bool(
                    rr._NO_PHONE_AT_THE_SEND, cn=cn, d=no_phone_sms,
                    params=params))
                conn = _FakeConn(
                    aggregate_rows=[
                        _agg_row(
                            NOTICE_ID, "rr-hana",
                            suppressions=[
                                withdrawn_email["detail"], "no_endpoint"],
                            no_phone=np,
                            withdrawn_unsent=w),
                    ],
                    high_need_by_notice={NOTICE_ID: [("rr-hana", True)]},
                )
                got = rr.derive_unreached(conn, tenant_id=TENANT_ID,
                                          notice_id=NOTICE_ID)
                if expect_task:
                    self.assertEqual(got, [{
                        "notice_id": NOTICE_ID, "member_ref": "rr-hana",
                        "reason": "endpoint_suppressed", "high_need": True,
                        "refused": None,
                    }], f"dropped high-need no-phone person for {cn}")
                else:
                    self.assertEqual(got, [],
                                     f"tasked held-routine ended person for {cn}")


if __name__ == "__main__":
    unittest.main()
