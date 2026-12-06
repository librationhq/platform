"""#872 — AN ENDED NOTICE'S UNKNOWN-OUTCOME LEG CLOSES FOR EVERY NOTICE (zero-DB).

Witnesses the Gate 3 protection cure for issue #872 directly through the public
entry point `derive_unreached`, evaluating the REAL SQL predicates emitted by
`packages/spine/notify/restore_reach.py` under 3-valued PostgreSQL boolean
semantics with an explicit clock (no wall clock, no database).

Complements the live-PG witnesses in:
  * `test_withdrawn_fallback_attack_r1.py` (F1a, F1b, F2a, F2b, and S1 parity),
  * `test_confession_told_first.py::test_w15_*` (ordinary SMS-only lost at end),
  * `test_restore_reach_held_end_unit.py` (#904 preservation).

Failure modes named ahead of the cure:
  * F1a  ordinary person on an ended ordinary notice with an `outcome_ambiguous`
         SMS and a withdrawn-by-end email is dropped (`[]` instead of
         `outcome_unknown`);
  * F1b  high-need person in the same shape gets no task (`[]` instead of
         `outcome_unknown`);
  * F2a  ordinary person whose resend was queued, sealed
         (`delivery.resent_on_ambiguity`), then withdrawn by an ordinary
         notice's end (`endpoint_suppressed`, not `outcome_ambiguous`) is
         dropped — including when `attempt_count` was reset to 0;
  * F2b  high-need person in the same withdrawn-resend shape gets no task;
  * F3   ordinary SMS-only person whose text is `outcome_ambiguous` at an
         ordinary notice's end (`notice_resolved` or `expired`) is dropped
         (widening `test_w15` from `[]` to `outcome_unknown`);
  * F4   ordinary or high-need person with `outcome_ambiguous` SMS beside a
         `no_endpoint` email on an ended ordinary notice gets the wrong word
         (`endpoint_suppressed`) instead of Ruling 131's `outcome_unknown`;
  * F5   R5 split on an ended ordinary notice with `outcome_ambiguous` SMS
         beside a live `dispatched` email (59 min vs 61 min): ordinary person
         must wait until email lapses, high-need person must open immediately;
  * F6   regressions: live notice (`dispatching` / `notice_active`) closes an
         unresent ambiguous leg early; `#904` held-routine unsent withdrawal
         opens a task; `#871` failed/timed-out/never-attempted shapes regress;
         unsealed withdrawal with mutated `attempt_count=2` opens
         `outcome_unknown`; typed resolve reason saying `"delivered first"`
         opens a task; reached person is tasked; `sending` row closes early;
         `failed` loses precedence to `outcome_unknown`; `declaration_revoked`
         closes an ordinary person's clock; unknown suppression word is
         silently bypassed; confessions change behaviour;
  * F7   SQL hygiene (balanced parentheses, every `%(...)s` bound) and full
         10-state notice matrix parity with 0130's resend refusal predicate.

Fixtures are fictional (`rr872-*` refs, fixed synthetic UUIDs, explicit clock).
"""
from datetime import datetime, timedelta, timezone
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import restore_reach as rr  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000000872"
NOTICE_ID = "00000000-0000-4000-8000-000000000873"
OTHER_NOTICE_ID = "00000000-0000-4000-8000-000000000874"
NOW = datetime(2026, 11, 24, 9, 0, tzinfo=timezone.utc)

_POLICY_ROWS = [
    ("channel_timeout_sms", {"minutes": 30}),
    ("channel_timeout_email", {"minutes": 60}),
    ("restore_reach_opens_at_timeout", {"immediate": True}),
    ("high_need_pages_at_timeout", {"immediate": True}),
]

_ALL_NOTICE_STATES = (
    "draft", "pending_approval", "approved", "withdrawn", "rejected",
    "dispatching", "notice_active", "dispatch_expired",
    "notice_resolved", "expired",
)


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


def _like(val, pat):
    if val is None or pat is None:
        return None
    regex = "^" + ".*".join(re.escape(p) for p in pat.split("%")) + "$"
    return re.match(regex, val) is not None


def _eval_sql_expr(expr, *, cn, d, params, now, resend_sealed=False,
                   proven_at_end=False):
    """Faithful 3-valued PostgreSQL evaluator for `restore_reach.py`'s row
    predicates (`_REACH_PROVEN`, `_CLOSED`, `_EXHAUSTED`, `_SIBLING_CANCELLED`,
    `_ENDED_UNKNOWN`, `_ENDED_STOPPED`, `_NEVER_SENDS`, `_LIVE`,
    `_NO_PHONE_AT_THE_SEND`, `_WITHDRAWN_UNSENT`, `_NO_ATTEMPT_ROW`)."""
    text = expr.replace(rr._RESEND_SEALED,
                        "TRUE" if resend_sealed else "FALSE")
    for home in ("spine.event_staging", "spine.events"):
        text = text.replace(rr._PROVEN_AT_END.format(home=home),
                            "TRUE" if proven_at_end else "FALSE")
    tokens = re.findall(
        r"%\(\w+\)s|=>|<=|>=|<>|\(|\)|'[^']*'|[+\-=<>*,]|[A-Za-z_][A-Za-z0-9_.]*",
        text,
    )
    pos = 0

    def peek(offset=0):
        idx = pos + offset
        return tokens[idx] if idx < len(tokens) else None

    def take(expected=None):
        nonlocal pos
        tok = tokens[pos]
        if expected is not None and tok != expected:
            raise AssertionError(f"expected {expected!r}, got {tok!r} near {tokens[max(0, pos - 4):pos + 6]}")
        pos += 1
        return tok

    def parse_primary():
        tok = take()
        if tok == "TRUE":
            return True
        if tok == "FALSE":
            return False
        if tok == "NULL":
            return None
        if tok.startswith("'") and tok.endswith("'"):
            return tok[1:-1]
        if tok.startswith("%(") and tok.endswith(")s"):
            return params[tok[2:-2]]
        if tok == "now":
            take("(")
            take(")")
            return now
        if tok == "coalesce":
            take("(")
            left = parse_arith()
            take(",")
            right = parse_arith()
            take(")")
            return right if left is None else left
        if tok == "make_interval":
            take("(")
            unit = take()
            take("=>")
            val = parse_arith()
            take(")")
            if unit != "mins":
                raise AssertionError(f"unexpected interval unit: {unit!r}")
            return None if val is None else timedelta(minutes=val)
        if tok == "CASE":
            target = parse_arith()
            matched = None
            while peek() == "WHEN":
                take("WHEN")
                when_val = parse_arith()
                take("THEN")
                then_val = parse_arith()
                if matched is None and target is not None and target == when_val:
                    matched = then_val
            if peek() == "ELSE":
                take("ELSE")
                else_val = parse_arith()
                if matched is None:
                    matched = else_val
            take("END")
            return matched
        if tok.startswith("cn."):
            return cn[tok[3:]]
        if tok.startswith("d."):
            return d[tok[2:]]
        raise AssertionError(f"unsupported SQL token: {tok!r}")

    def parse_arith():
        val = parse_primary()
        while peek() == "+":
            take("+")
            right = parse_primary()
            val = None if (val is None or right is None) else (val + right)
        return val

    def parse_atom():
        if peek() == "(":
            take("(")
            val = parse_or()
            take(")")
            return val
        left = parse_arith()
        nxt = peek()
        if nxt == "IS":
            take("IS")
            if peek() == "NOT":
                take("NOT")
                take("NULL")
                return left is not None
            take("NULL")
            return left is None
        if nxt == "NOT" and peek(1) == "IN":
            take("NOT")
            take("IN")
            take("(")
            items = [parse_arith()]
            while peek() == ",":
                take(",")
                items.append(parse_arith())
            take(")")
            return None if left is None else (left not in items)
        if nxt == "IN":
            take("IN")
            take("(")
            items = [parse_arith()]
            while peek() == ",":
                take(",")
                items.append(parse_arith())
            take(")")
            return None if left is None else (left in items)
        if nxt == "NOT" and peek(1) == "LIKE":
            take("NOT")
            take("LIKE")
            if peek() == "ANY":
                take("ANY")
                take("(")
                arr = parse_arith()
                take(")")
                return _not3(_any_like(left, arr))
            return _not3(_like(left, parse_arith()))
        if nxt == "LIKE":
            take("LIKE")
            if peek() == "ANY":
                take("ANY")
                take("(")
                arr = parse_arith()
                take(")")
                return _any_like(left, arr)
            return _like(left, parse_arith())
        if nxt in ("=", "<>", ">", "<="):
            op = take()
            if op == "=" and peek() == "ANY":
                take("ANY")
                take("(")
                arr = parse_arith()
                take(")")
                return None if left is None else (left in arr)
            right = parse_arith()
            if left is None or right is None:
                return None
            if op == "=":
                return left == right
            if op == "<>":
                return left != right
            if op == ">":
                return left > right
            return left <= right
        return left

    def _any_like(val, arr):
        res = False
        for pat in arr:
            res = _or3(res, _like(val, pat))
        return res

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


def _pg_bool_or(vals):
    non_null = [v for v in vals if v is not None]
    return any(non_null) if non_null else None


def _pg_bool_and(vals):
    non_null = [v for v in vals if v is not None]
    return all(non_null) if non_null else None


def _extract_select_expressions(sql):
    """Split the top-level SELECT list of `derive_unreached`'s aggregate query."""
    m = re.search(r"SELECT\s+(.*?)\s+FROM\s+spine\.delivery_projections\s+d\b",
                  sql, re.S)
    if not m:
        raise AssertionError(f"could not parse SELECT list from:\n{sql}")
    select_body = m.group(1)
    parts = []
    depth = 0
    in_str = False
    start = 0
    for i, ch in enumerate(select_body):
        if ch == "'":
            in_str = not in_str
        elif not in_str:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            elif ch == "," and depth == 0:
                parts.append(select_body[start:i].strip())
                start = i + 1
    parts.append(select_body[start:].strip())
    return parts


def _eval_aggregate_column(col_sql, rows_for_person, *, cn, params, now):
    """Evaluate one aggregate column from `derive_unreached`'s real SQL."""
    s = col_sql.strip()
    if s == "d.notice_id":
        return cn["notice_id"]
    if s == "d.recipient_ref":
        return rows_for_person[0]["recipient_ref"]
    if s.startswith("bool_or(") and s.endswith(")"):
        inner = s[len("bool_or("):-1]
        return _pg_bool_or(
            _eval_sql_expr(inner, cn=cn, d=r, params=params, now=now,
                           resend_sealed=r.get("resend_sealed", False),
                           proven_at_end=r.get("proven_at_end", False))
            for r in rows_for_person
        )
    if s.startswith("bool_and(") and s.endswith(")"):
        inner = s[len("bool_and("):-1]
        return _pg_bool_and(
            _eval_sql_expr(inner, cn=cn, d=r, params=params, now=now,
                           resend_sealed=r.get("resend_sealed", False),
                           proven_at_end=r.get("proven_at_end", False))
            for r in rows_for_person
        )
    if s.startswith("(bool_or(") and ") AND bool_and(" in s and s.endswith(")"):
        body = s[1:-1]
        split_at = body.index(") AND bool_and(")
        left_inner = body[len("bool_or("):split_at]
        right_inner = body[split_at + len(") AND bool_and("):-1]
        lv = _pg_bool_or(
            _eval_sql_expr(left_inner, cn=cn, d=r, params=params, now=now,
                           resend_sealed=r.get("resend_sealed", False),
                           proven_at_end=r.get("proven_at_end", False))
            for r in rows_for_person
        )
        rv = _pg_bool_and(
            _eval_sql_expr(right_inner, cn=cn, d=r, params=params, now=now,
                           resend_sealed=r.get("resend_sealed", False),
                           proven_at_end=r.get("proven_at_end", False))
            for r in rows_for_person
        )
        return _and3(lv, rv)
    if "array_agg(DISTINCT coalesce(d.detail,''))" in s:
        vals = sorted({
            ("" if r.get("detail") is None else r["detail"])
            for r in rows_for_person if r["state"] == "endpoint_suppressed"
        })
        return vals or None
    if "array_agg(DISTINCT d.channel)" in s:
        known = set(params["known"])
        vals = sorted({
            r["channel"] for r in rows_for_person if r["channel"] not in known
        })
        return vals or None
    raise AssertionError(f"unexpected aggregate column in SQL: {s}")


class _SqlEvalCursor:
    """Fake psycopg cursor that executes `derive_unreached`'s REAL aggregate
    SQL against in-memory notices and delivery rows using an explicit clock."""

    def __init__(self, *, notices, delivery_rows, high_need_by_notice,
                 now=NOW):
        self._notices = {n["notice_id"]: n for n in notices}
        self._delivery_rows = list(delivery_rows)
        self._high_need_by_notice = high_need_by_notice
        self._now = now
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
            exprs = _extract_select_expressions(sql)
            target_notice = params.get("n")
            grouped = {}
            for row in self._delivery_rows:
                nid = row["notice_id"]
                if target_notice is not None and nid != target_notice:
                    continue
                grouped.setdefault((nid, row["recipient_ref"]), []).append(row)
            out = []
            for (nid, _ref), group in sorted(grouped.items()):
                cn = self._notices[nid]
                out.append(tuple(
                    _eval_aggregate_column(col, group, cn=cn, params=params,
                                           now=self._now)
                    for col in exprs
                ))
            self._last = out
        elif "FROM spine.notices n" in sql and "impact_snapshots" in sql:
            nid = params["n"]
            self._last = [(ref, flag, True)
                          for ref, flag in self._high_need_by_notice[nid]]
        else:
            raise AssertionError(f"unexpected SQL in evaluator cursor: {sql}")

    def fetchone(self):
        return self._last[0] if self._last else None

    def fetchall(self):
        return list(self._last)


class _SqlEvalConn:
    closed = False

    def __init__(self, *, notices, delivery_rows, high_need_by_notice,
                 now=NOW):
        self.cur = _SqlEvalCursor(
            notices=notices,
            delivery_rows=delivery_rows,
            high_need_by_notice=high_need_by_notice,
            now=now,
        )

    def cursor(self):
        return self.cur


def _notice(notice_id=NOTICE_ID, *, state="notice_resolved",
            harm_correction=False, safety_adjacent=False, urgency="elevated"):
    return {
        "notice_id": notice_id,
        "state": state,
        "harm_correction": harm_correction,
        "safety_adjacent": safety_adjacent,
        "urgency": urgency,
    }


def _row(recipient_ref, channel, state, *, detail=None, attempt_count=1,
         accepted_at=None, resend_sealed=False, notice_id=NOTICE_ID):
    return {
        "notice_id": notice_id,
        "recipient_ref": recipient_ref,
        "channel": channel,
        "state": state,
        "detail": detail,
        "attempt_count": attempt_count,
        "accepted_at": accepted_at,
        "resend_sealed": resend_sealed,
    }


def _derive(notices, rows, high_need, *, notice_id=NOTICE_ID, now=NOW,
            errors=None):
    conn = _SqlEvalConn(
        notices=notices,
        delivery_rows=rows,
        high_need_by_notice=high_need,
        now=now,
    )
    return rr.derive_unreached(
        conn, tenant_id=TENANT_ID, notice_id=notice_id, errors=errors), conn


class RestoreReach872UnitTest(unittest.TestCase):
    # ── F1a & F1b · ambiguous SMS + withdrawn-by-end email on ended notice ─
    def test_F1a_F1b_ambiguous_sms_and_withdrawn_email_on_ended_ordinary_notice(
            self):
        """F1a (Amy, ordinary) and F1b (Hana, high-need) on both `notice_resolved`
        and `expired` ordinary notices: both must open `outcome_unknown`."""
        for end_state, end_detail in (
            ("notice_resolved",
             "deferred — notice resolved: never sent — the power is back on"),
            ("expired",
             "deferred — notice expired: never sent — the expiry passed"),
        ):
            with self.subTest(end_state=end_state):
                got, _ = _derive(
                    [_notice(state=end_state)],
                    [
                        _row("rr872-amy", "sms", "outcome_ambiguous",
                             attempt_count=1),
                        _row("rr872-amy", "email", "endpoint_suppressed",
                             detail=end_detail, attempt_count=0),
                        _row("rr872-hana", "sms", "outcome_ambiguous",
                             attempt_count=1),
                        _row("rr872-hana", "email", "endpoint_suppressed",
                             detail=end_detail, attempt_count=0),
                    ],
                    {NOTICE_ID: [("rr872-amy", False), ("rr872-hana", True)]},
                )
                self.assertEqual(got, [
                    {"notice_id": NOTICE_ID, "member_ref": "rr872-amy",
                     "reason": "outcome_unknown", "high_need": False,
                     "refused": None},
                    {"notice_id": NOTICE_ID, "member_ref": "rr872-hana",
                     "reason": "outcome_unknown", "high_need": True,
                     "refused": None},
                ])

    # ── F2a & F2b · sealed resend withdrawn by ordinary notice's end ──────
    def test_F2a_F2b_sealed_resend_withdrawn_by_end_ordinary_and_high_need(
            self):
        """F2a (Ivy, ordinary) and F2b (Hal, high-need): SMS resend was queued
        and sealed (`delivery.resent_on_ambiguity`), held by a freeze, then
        withdrawn by the notice's end (`endpoint_suppressed`, not
        `outcome_ambiguous`). Keyed on the seal even if `attempt_count` is 0."""
        end_detail = "release refused: frozen — notice resolved: never sent — done"
        for attempts in (1, 0):
            with self.subTest(attempt_count=attempts):
                got, _ = _derive(
                    [_notice(state="notice_resolved")],
                    [
                        _row("rr872-ivy", "sms", "endpoint_suppressed",
                             detail=end_detail, attempt_count=attempts,
                             resend_sealed=True),
                        _row("rr872-ivy", "email", "endpoint_suppressed",
                             detail=end_detail, attempt_count=0,
                             resend_sealed=False),
                        _row("rr872-hal", "sms", "endpoint_suppressed",
                             detail=end_detail, attempt_count=attempts,
                             resend_sealed=True),
                        _row("rr872-hal", "email", "endpoint_suppressed",
                             detail=end_detail, attempt_count=0,
                             resend_sealed=False),
                    ],
                    {NOTICE_ID: [("rr872-ivy", False), ("rr872-hal", True)]},
                )
                self.assertEqual(got, [
                    {"notice_id": NOTICE_ID, "member_ref": "rr872-hal",
                     "reason": "outcome_unknown", "high_need": True,
                     "refused": None},
                    {"notice_id": NOTICE_ID, "member_ref": "rr872-ivy",
                     "reason": "outcome_unknown", "high_need": False,
                     "refused": None},
                ])

    # ── F3 · ordinary SMS-only lost row at its end (`test_w15` widened) ───
    def test_F3_ordinary_sms_only_ambiguous_at_end_opens_outcome_unknown(self):
        """`test_confession_told_first.py::test_w15`: an ordinary notice's
        single-channel `outcome_ambiguous` row at its end (`notice_resolved` or
        `expired`) now closes under Ruling 131's `outcome_unknown`."""
        for end_state in ("notice_resolved", "expired"):
            with self.subTest(end_state=end_state):
                got, _ = _derive(
                    [_notice(state=end_state, urgency="routine")],
                    [_row("rr872-pat", "sms", "outcome_ambiguous",
                          attempt_count=1)],
                    {NOTICE_ID: [("rr872-pat", False)]},
                )
                self.assertEqual(got, [{
                    "notice_id": NOTICE_ID,
                    "member_ref": "rr872-pat",
                    "reason": "outcome_unknown",
                    "high_need": False,
                    "refused": None,
                }])

    # ── F4 · S1 parity: ambiguous SMS beside `no_endpoint` email ──────────
    def test_F4_ambiguous_sms_beside_no_endpoint_uses_true_word_outcome_unknown(
            self):
        """S1's Abe (ordinary) and Hugo (high-need) had a real SMS attempted
        whose outcome is unknown, beside a `no_endpoint` email. On an ended
        notice, Ruling 131's true word `outcome_unknown` takes precedence over
        `endpoint_suppressed` (matching Amy and Hana, and #512's test_w20)."""
        got, _ = _derive(
            [_notice(state="notice_resolved")],
            [
                _row("rr872-abe", "sms", "outcome_ambiguous", attempt_count=1),
                _row("rr872-abe", "email", "endpoint_suppressed",
                     detail="no_endpoint", attempt_count=0),
                _row("rr872-hugo", "sms", "outcome_ambiguous", attempt_count=1),
                _row("rr872-hugo", "email", "endpoint_suppressed",
                     detail="no_endpoint", attempt_count=0),
                _row("rr872-ivy2", "sms", "endpoint_suppressed",
                     detail="notice resolved: never sent — done",
                     attempt_count=1, resend_sealed=True),
                _row("rr872-ivy2", "email", "endpoint_suppressed",
                     detail="no_endpoint", attempt_count=0),
            ],
            {NOTICE_ID: [
                ("rr872-abe", False),
                ("rr872-hugo", True),
                ("rr872-ivy2", False),
            ]},
        )
        self.assertEqual(got, [
            {"notice_id": NOTICE_ID, "member_ref": "rr872-abe",
             "reason": "outcome_unknown", "high_need": False, "refused": None},
            {"notice_id": NOTICE_ID, "member_ref": "rr872-hugo",
             "reason": "outcome_unknown", "high_need": True, "refused": None},
            {"notice_id": NOTICE_ID, "member_ref": "rr872-ivy2",
             "reason": "outcome_unknown", "high_need": False, "refused": None},
        ])

    # ── F5 · R5 split: live dispatched email beside ended ambiguous SMS ───
    def test_F5_r5_split_ordinary_waits_for_live_email_while_high_need_opens(
            self):
        """On an ended ordinary notice, an `outcome_ambiguous` SMS beside a
        live `dispatched` email (59 min old) holds an ordinary person until her
        60-min email window lapses (61 min -> `outcome_unknown`), while a
        high-need person opens `outcome_unknown` immediately at 59 min."""
        got, _ = _derive(
            [_notice(state="notice_resolved")],
            [
                _row("rr872-ord-59", "sms", "outcome_ambiguous",
                     attempt_count=1),
                _row("rr872-ord-59", "email", "dispatched",
                     accepted_at=NOW - timedelta(minutes=59)),
                _row("rr872-ord-61", "sms", "outcome_ambiguous",
                     attempt_count=1),
                _row("rr872-ord-61", "email", "dispatched",
                     accepted_at=NOW - timedelta(minutes=61)),
                _row("rr872-hn-59", "sms", "outcome_ambiguous",
                     attempt_count=1),
                _row("rr872-hn-59", "email", "dispatched",
                     accepted_at=NOW - timedelta(minutes=59)),
            ],
            {NOTICE_ID: [
                ("rr872-ord-59", False),
                ("rr872-ord-61", False),
                ("rr872-hn-59", True),
            ]},
        )
        self.assertEqual(got, [
            {"notice_id": NOTICE_ID, "member_ref": "rr872-hn-59",
             "reason": "outcome_unknown", "high_need": True, "refused": None},
            {"notice_id": NOTICE_ID, "member_ref": "rr872-ord-61",
             "reason": "outcome_unknown", "high_need": False, "refused": None},
        ])

    # ── F6 · anti-regression controls (#904, #871, live notices, edges) ───
    def test_F6_live_notice_keeps_unresent_ambiguous_row_open_until_exhausted(
            self):
        """While a notice is still live (`dispatching` or `notice_active`), an
        unresent `outcome_ambiguous` row (attempt 1, no seal) is still the
        reconciler's work — even beside `no_endpoint` or `failed` (ordinary).
        Once exhausted (attempt 2 or sealed), it opens `outcome_unknown`."""
        for live_state in ("dispatching", "notice_active"):
            with self.subTest(live_state=live_state):
                got, _ = _derive(
                    [_notice(state=live_state)],
                    [
                        _row("rr872-live-ord", "sms", "outcome_ambiguous",
                             attempt_count=1),
                        _row("rr872-live-ord", "email", "queued",
                             attempt_count=0),
                        _row("rr872-live-hn", "sms", "outcome_ambiguous",
                             attempt_count=1),
                        _row("rr872-live-hn", "email", "endpoint_suppressed",
                             detail="no_endpoint", attempt_count=0),
                        _row("rr872-live-fail", "sms", "failed",
                             attempt_count=1),
                        _row("rr872-live-fail", "email", "outcome_ambiguous",
                             attempt_count=1),
                        _row("rr872-exhausted", "sms", "outcome_ambiguous",
                             attempt_count=2, resend_sealed=True),
                    ],
                    {NOTICE_ID: [
                        ("rr872-live-ord", False),
                        ("rr872-live-hn", True),
                        ("rr872-live-fail", False),
                        ("rr872-exhausted", False),
                    ]},
                )
                self.assertEqual(got, [{
                    "notice_id": NOTICE_ID,
                    "member_ref": "rr872-exhausted",
                    "reason": "outcome_unknown",
                    "high_need": False,
                    "refused": None,
                }])

    def test_F6_preserves_904_held_unsent_and_871_controls_and_edge_cases(self):
        """Preserves:
          * #904: held routine notice ended unsent tasks nobody (even beside
            `no_endpoint` / `opted_out`, ordinary or high-need);
          * #871: failed SMS + withdrawn email -> `channel_failed`; timed-out
            SMS + withdrawn email -> `unreached_timeout`; unsealed withdrawal
            even with mutated `attempt_count=2` -> tasks nobody;
          * #512 W15: typed resolve reason carrying `"cancelled: sms delivered
            first"` with no resend seal -> tasks nobody;
          * reached person (`gateway_accepted`) beside ambiguous -> untasked;
          * `sending` row at end -> stays in motion (untasked);
          * `failed` + `outcome_ambiguous` at end -> `channel_failed` wins;
          * `declaration_revoked` beside `outcome_ambiguous` (ordinary) ->
            untasked;
          * non-confession unanchored `"delivered first"` (not `": never sent"`,
            not `_SIBLING_CANCELLED`) even with resend seal -> not matched."""
        end_detail = "held for quiet hours — notice resolved: never sent — done"
        spoofed_detail = (
            "held for quiet hours — notice resolved: never sent — "
            "the outage ended — cancelled: sms delivered first"
        )
        got, _ = _derive(
            [_notice(state="notice_resolved", urgency="routine")],
            [
                # #904: held unsent + no_endpoint (ordinary & high-need)
                _row("rr872-904-ord", "sms", "endpoint_suppressed",
                     detail=end_detail, attempt_count=0),
                _row("rr872-904-ord", "email", "endpoint_suppressed",
                     detail="no_endpoint", attempt_count=0),
                _row("rr872-904-hn", "sms", "endpoint_suppressed",
                     detail=end_detail, attempt_count=0),
                _row("rr872-904-hn", "email", "endpoint_suppressed",
                     detail="opted_out", attempt_count=0),
                # unsealed withdrawal with mutated attempt_count=2
                _row("rr872-unsealed-2", "sms", "endpoint_suppressed",
                     detail=end_detail, attempt_count=2, resend_sealed=False),
                # typed resolve reason spoofing sibling cancel (no resend seal)
                _row("rr872-spoof", "sms", "endpoint_suppressed",
                     detail=spoofed_detail, attempt_count=0),
                _row("rr872-spoof", "email", "endpoint_suppressed",
                     detail=spoofed_detail, attempt_count=0),
                # reached beside ambiguous -> untasked
                _row("rr872-reached", "sms", "gateway_accepted",
                     accepted_at=NOW - timedelta(minutes=5)),
                _row("rr872-reached", "email", "outcome_ambiguous",
                     attempt_count=1),
                # sending row at end -> stays in motion
                _row("rr872-sending", "sms", "sending", attempt_count=1),
                # declaration_revoked beside ambiguous (ordinary) -> untasked
                _row("rr872-revoked", "sms", "outcome_ambiguous",
                     attempt_count=1),
                _row("rr872-revoked", "email", "endpoint_suppressed",
                     detail="declaration_revoked", attempt_count=0),
                # #871: failed + withdrawn -> channel_failed
                _row("rr872-871-fail", "sms", "failed", attempt_count=1),
                _row("rr872-871-fail", "email", "endpoint_suppressed",
                     detail=end_detail, attempt_count=0),
                # #871: timed-out + withdrawn -> unreached_timeout
                _row("rr872-871-to", "sms", "dispatched",
                     accepted_at=NOW - timedelta(minutes=31)),
                _row("rr872-871-to", "email", "endpoint_suppressed",
                     detail=end_detail, attempt_count=0),
                # failed + ambiguous -> channel_failed takes precedence
                _row("rr872-dead-and-unk", "sms", "failed", attempt_count=1),
                _row("rr872-dead-and-unk", "email", "outcome_ambiguous",
                     attempt_count=1),
            ],
            {NOTICE_ID: [
                ("rr872-904-ord", False),
                ("rr872-904-hn", True),
                ("rr872-unsealed-2", False),
                ("rr872-spoof", False),
                ("rr872-reached", False),
                ("rr872-sending", False),
                ("rr872-revoked", False),
                ("rr872-871-fail", False),
                ("rr872-871-to", False),
                ("rr872-dead-and-unk", False),
            ]},
        )
        self.assertEqual(got, [
            {"notice_id": NOTICE_ID, "member_ref": "rr872-871-fail",
             "reason": "channel_failed", "high_need": False, "refused": None},
            {"notice_id": NOTICE_ID, "member_ref": "rr872-871-to",
             "reason": "unreached_timeout", "high_need": False,
             "refused": None},
            {"notice_id": NOTICE_ID, "member_ref": "rr872-dead-and-unk",
             "reason": "channel_failed", "high_need": False, "refused": None},
        ])

    def test_F6_unknown_suppression_beside_ended_ambiguous_still_refuses(self):
        """An unruled suppression word beside an `outcome_ambiguous` leg on an
        ended notice still raises `UnknownSuppressionReason` (named notice) and
        refuses the notice without starving clean notices (campus sweep)."""
        notices = [
            _notice(NOTICE_ID, state="notice_resolved"),
            _notice(OTHER_NOTICE_ID, state="notice_resolved"),
        ]
        rows = [
            _row("rr872-bad", "sms", "outcome_ambiguous", notice_id=NOTICE_ID),
            _row("rr872-bad", "email", "endpoint_suppressed",
                 detail="unruled_suppression_word", attempt_count=0,
                 notice_id=NOTICE_ID),
            _row("rr872-good", "sms", "outcome_ambiguous",
                 notice_id=OTHER_NOTICE_ID),
        ]
        high = {
            NOTICE_ID: [("rr872-bad", False)],
            OTHER_NOTICE_ID: [("rr872-good", False)],
        }
        with self.assertRaises(rr.UnknownSuppressionReason):
            _derive(notices, rows, high, notice_id=NOTICE_ID)

        errors = []
        with self.assertLogs("packages.spine.notify.restore_reach", "ERROR"):
            swept, _ = _derive(notices, rows, high, notice_id=None,
                               errors=errors)
        self.assertEqual(errors, [{"notice_id": NOTICE_ID,
                                   "code": "unknown_suppression_reason"}])
        by_ref = {r["member_ref"]: r for r in swept}
        self.assertIn("rr872-bad", by_ref)
        self.assertIn("rr872-good", by_ref)
        self.assertIsNotNone(by_ref["rr872-bad"]["refused"])
        self.assertIsNone(by_ref["rr872-bad"]["reason"])
        self.assertEqual(by_ref["rr872-good"]["reason"], "outcome_unknown")
        self.assertIsNone(by_ref["rr872-good"]["refused"])

    def test_F6_confession_behaviour_is_strictly_preserved(self):
        """Ended confessions keep exact HR-2 semantics: ambiguous and sealed
        withdrawn legs close `outcome_unknown`; unsealed withdrawn legs stay
        untasked; live confessions keep ambiguous rows open."""
        end_detail = "notice resolved: never sent — confession ended"
        ended_got, _ = _derive(
            [_notice(state="notice_resolved", harm_correction=True)],
            [
                _row("rr872-c-amb", "sms", "outcome_ambiguous"),
                _row("rr872-c-res", "sms", "endpoint_suppressed",
                     detail=end_detail, attempt_count=0, resend_sealed=True),
                _row("rr872-c-uns", "sms", "endpoint_suppressed",
                     detail=end_detail, attempt_count=2, resend_sealed=False),
            ],
            {NOTICE_ID: [
                ("rr872-c-amb", False),
                ("rr872-c-res", False),
                ("rr872-c-uns", False),
            ]},
        )
        self.assertEqual(ended_got, [
            {"notice_id": NOTICE_ID, "member_ref": "rr872-c-amb",
             "reason": "outcome_unknown", "high_need": False, "refused": None},
            {"notice_id": NOTICE_ID, "member_ref": "rr872-c-res",
             "reason": "outcome_unknown", "high_need": False, "refused": None},
        ])

        live_got, _ = _derive(
            [_notice(state="notice_active", harm_correction=True)],
            [_row("rr872-c-live", "sms", "outcome_ambiguous")],
            {NOTICE_ID: [("rr872-c-live", False)]},
        )
        self.assertEqual(live_got, [])

    # ── F7 · SQL hygiene and exhaustive 10-state notice matrix ────────────
    def test_F7_sql_hygiene_and_full_10_state_predicate_matrix(self):
        """Emitted SQL has balanced parentheses, binds every `%(...)s` param,
        and `_ENDED_UNKNOWN` / `_ENDED_STOPPED` match 0130's exact ended-notice
        predicate across all 10 `spine.notices.state` values for both ordinary
        notices and confessions (while preserving #871's mark discipline)."""
        _, conn = _derive([_notice()], [], {})
        agg_calls = [(sql, params) for sql, params in conn.cur.executed
                     if "GROUP BY d.notice_id, d.recipient_ref" in sql]
        self.assertEqual(len(agg_calls), 1)
        sql, params = agg_calls[0]

        depth = 0
        for ch in sql:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                self.assertGreaterEqual(depth, 0, "unmatched ')' in SQL")
        self.assertEqual(depth, 0, "unclosed '(' in SQL")

        placeholders = set(re.findall(r"%\((\w+)\)s", sql))
        self.assertTrue(placeholders.issubset(params.keys()),
                        f"unbound SQL params: {placeholders - params.keys()}")

        amb_row = _row("rr872-m", "sms", "outcome_ambiguous")
        withdrawn_row = _row("rr872-m", "sms", "endpoint_suppressed",
                             detail="notice resolved: never sent — done")
        non_end_delivered_row = _row("rr872-m", "sms", "endpoint_suppressed",
                                     detail="custom note delivered first")
        for harm in (False, True):
            for state in _ALL_NOTICE_STATES:
                cn = _notice(state=state, harm_correction=harm)
                ended = state not in ("dispatching", "notice_active")
                # outcome_ambiguous: closed & stopped iff ended (ordinary OR confession)
                self.assertIs(
                    _eval_sql_expr(rr._ENDED_UNKNOWN, cn=cn, d=amb_row,
                                   params=params, now=NOW),
                    ended, (harm, state, "amb_unknown"))
                self.assertIs(
                    _eval_sql_expr(rr._ENDED_STOPPED, cn=cn, d=amb_row,
                                   params=params, now=NOW),
                    ended, (harm, state, "amb_stopped"))
                # withdrawn by end + sealed: closed iff ended; unsealed: never closed
                self.assertIs(
                    _eval_sql_expr(rr._ENDED_UNKNOWN, cn=cn, d=withdrawn_row,
                                   params=params, now=NOW, resend_sealed=True),
                    ended, (harm, state, "withdrawn_sealed_unknown"))
                self.assertIs(
                    _eval_sql_expr(rr._ENDED_UNKNOWN, cn=cn, d=withdrawn_row,
                                   params=params, now=NOW, resend_sealed=False),
                    False, (harm, state, "withdrawn_unsealed_unknown"))
                self.assertIs(
                    _eval_sql_expr(rr._ENDED_STOPPED, cn=cn, d=withdrawn_row,
                                   params=params, now=NOW, resend_sealed=False),
                    ended, (harm, state, "withdrawn_stopped"))
                # non-end "delivered first" stays confession-only (#871 discipline)
                self.assertIs(
                    _eval_sql_expr(rr._ENDED_UNKNOWN, cn=cn,
                                   d=non_end_delivered_row, params=params,
                                   now=NOW, resend_sealed=True),
                    ended and harm, (harm, state, "non_end_delivered_unknown"))
                self.assertIs(
                    _eval_sql_expr(rr._ENDED_STOPPED, cn=cn,
                                   d=non_end_delivered_row, params=params,
                                   now=NOW, resend_sealed=False),
                    ended and harm, (harm, state, "non_end_delivered_stopped"))


if __name__ == "__main__":
    unittest.main()
