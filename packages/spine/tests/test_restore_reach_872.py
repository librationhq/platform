"""#872 — ENDED-NOTICE AMBIGUOUS & WITHDRAWN-RESEND LEGS CLOSE UNDER
`outcome_unknown` FOR EVERY NOTICE (zero-DB unit tests).

Witnesses the SQL predicates (`_ENDED_UNKNOWN`, `_ENDED_STOPPED`, `_CLOSED`,
`_LIVE`, `_WITHDRAWN_UNSENT`, `_NO_ATTEMPT_ROW`) and `derive_unreached`
decision contract for #872 without starting a database, complementing the
DB-backed witnesses in `test_withdrawn_fallback_attack_r1.py` (F1a, F1b, F2a,
F2b, S1) and `test_confession_told_first.py` (W15):

  * M1 (F1a) ordinary person on an ended ordinary notice (`notice_resolved` or
             `expired`) whose SMS is `outcome_ambiguous` (attempt 1, unsealed)
             and whose held email was withdrawn by the end opens
             `outcome_unknown` (not dropped);
  * M2 (F1b) high-need person in the same shape opens `outcome_unknown` with
             `high_need=True`;
  * M3 (F2a) ordinary person on an ended ordinary notice whose resend on
             ambiguity was queued (`_RESEND_SEALED`) and then withdrawn by the
             end (`endpoint_suppressed`, `: never sent`) opens `outcome_unknown`
             — keyed on the seal, even if `attempt_count` was reset to 0;
  * M4 (F2b) high-need person in the same withdrawn-resend shape opens
             `outcome_unknown` with `high_need=True`;
  * M5 (W15 + S1 parity) single-channel SMS-only ordinary ended notice opens
             `outcome_unknown`; Abe (ordinary) and Hugo (high-need) with
             ambiguous SMS beside `no_endpoint` email open under the true word
             `outcome_unknown` (ruling 131), matching Amy and Hana;
  * M6 (R5 split) on an ended ordinary notice, an ambiguous SMS beside a still-
             live `dispatched` email waits for the 60-minute email window for
             an ordinary person (opening `outcome_unknown` once the email
             lapses), while a high-need person opens `outcome_unknown` at once;
  * M7 (live confinement) while a notice is still in effect (`dispatching` or
             `notice_active`), an unexhausted `outcome_ambiguous` row opens
             nothing for ordinary or high-need people on ordinary or confession
             notices;
  * M8 (#904 / DD-045 & zero-attempt protection) zero-attempt withdrawn rows
             (no resend seal) on ended routine, elevated, or confession notices
             open nothing — including beside `no_endpoint` / `opted_out` on
             quiet-holdable routine notices, with seat-typed `"delivered first"`
             reasons, or with a tampered `attempt_count = 2` and no seal;
             `declaration_revoked` beside `failed`, carrier-reached people, and
             `failed` taking priority over `outcome_ambiguous` all hold;
  * M9 (SQL structure, tenancy & lifted #872 marks) `_ENDED_UNKNOWN` and
             `_ENDED_STOPPED` widen to `_NOTICE_ENDED` while preserving
             `_RESEND_SEALED`, balanced SQL parentheses, bound params,
             `assert_session_tenant`, `d.tenant_id = %(t)s`, and all four
             #872 `@unittest.expectedFailure` marks are lifted from
             `test_withdrawn_fallback_attack_r1.py`.

Fixtures are fictional (`rr872-*` refs, synthetic hex UUIDs, zero real data).
"""
import ast
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import restore_reach as rr  # noqa: E402
from road import expected_failures  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
ATTACK_R1_REL = "packages/spine/tests/test_withdrawn_fallback_attack_r1.py"
ATTACK_R1_PATH = REPO / ATTACK_R1_REL

TENANT_ID = "a0000000-0000-4000-8000-00000000a872"
NOTICE_ID = "b0000000-0000-4000-8000-00000000b872"

_POLICY_ROWS = [
    ("channel_timeout_sms", {"minutes": 30}),
    ("channel_timeout_email", {"minutes": 60}),
    ("restore_reach_opens_at_timeout", {"immediate": True}),
    ("high_need_pages_at_timeout", {"immediate": True}),
]

_TIMEOUT_CLAUSE = (
    "(d.accepted_at IS NOT NULL "
    "AND d.accepted_at + make_interval(mins => CASE d.channel "
    "  WHEN 'sms' THEN %(sms)s "
    "  WHEN 'email' THEN %(email)s END) <= now())"
)


def _pg_bool_or(values):
    non_null = [v for v in values if v is not None]
    if not non_null:
        return None
    return any(non_null)


def _pg_bool_and(values):
    non_null = [v for v in values if v is not None]
    if not non_null:
        return None
    return all(non_null)


def _eval_sql_bool(expr, *, cn, d, params):
    """Faithful 3-valued PostgreSQL boolean evaluator over the real SQL
    predicates defined in `packages/spine/notify/restore_reach.py`."""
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

    def _like_any(val, pats):
        if val is None:
            return None
        return any(_like(val, p) for p in pats)

    def _eq_any(val, arr):
        if val is None:
            return None
        return val in arr

    resend_sealed = bool(d.get("resend_sealed", False))
    accepted_ago = d.get("accepted_minutes_ago")
    channel = d.get("channel")
    if accepted_ago is None:
        timed_out_tok = "FALSE"
    elif channel in params:
        timed_out_tok = "TRUE" if accepted_ago >= params[channel] else "FALSE"
    else:
        timed_out_tok = "NULL"

    text = expr.replace(rr._RESEND_SEALED, "TRUE" if resend_sealed else "FALSE")
    text = text.replace(_TIMEOUT_CLAUSE, timed_out_tok)
    tokens = re.findall(
        r"%\(\w+\)s|\(|\)|'[^']*'|<=|>=|<>|>|<|=|,|[A-Za-z_][A-Za-z0-9_.]*",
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
        if tok == "NULL":
            return None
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
        if nxt == "NOT" and pos + 1 < len(tokens) and tokens[pos + 1] == "LIKE":
            take("NOT")
            take("LIKE")
            if peek() == "ANY":
                take("ANY")
                take("(")
                pats = parse_value()
                take(")")
                return _not3(_like_any(left, pats))
            return _not3(_like(left, parse_value()))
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
            if peek() == "ANY":
                take("ANY")
                take("(")
                pats = parse_value()
                take(")")
                return _like_any(left, pats)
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
        if nxt == "<>":
            take("<>")
            right = parse_value()
            if left is None or right is None:
                return None
            return left != right
        if nxt == ">":
            take(">")
            right = parse_value()
            if left is None or right is None:
                return None
            return left > right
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


class _SqlEvalCursor:
    """Fake psycopg cursor that computes `derive_unreached`'s aggregate SQL
    columns by evaluating the ACTUAL SQL predicates from `restore_reach.py`
    against in-memory notice + delivery rows."""

    def __init__(self, *, notices, deliveries, high_need_by_notice):
        self._notices = notices
        self._deliveries = deliveries
        self._high_need_by_notice = high_need_by_notice
        self._last = []
        self.executed = []
        self.tenant_asserted = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self.executed.append((sql, params))
        if "spine.current_tenant()" in sql:
            self.tenant_asserted = True
            self._last = [(TENANT_ID,)]
        elif "FROM spine.send_policy" in sql:
            self._last = list(_POLICY_ROWS)
        elif "n.state = 'dispatch_expired'" in sql:
            self._last = []
        elif "GROUP BY d.notice_id, d.recipient_ref" in sql:
            self._last = self._compute_aggregates(params)
        elif "FROM spine.notices n" in sql and "impact_snapshots" in sql:
            nid = params["n"]
            self._last = [
                (ref, flag, True)
                for ref, flag in self._high_need_by_notice[nid]
            ]
        else:
            raise AssertionError(f"unexpected SQL in fake cursor: {sql}")

    def _compute_aggregates(self, params):
        target_nid = params["n"]
        grouped = {}
        for row in self._deliveries:
            nid = row["notice_id"]
            if target_nid is not None and nid != target_nid:
                continue
            grouped.setdefault((nid, row["recipient_ref"]), []).append(row)

        live_expr = rr._LIVE.format(
            closed=rr._CLOSED, stopped=rr._ENDED_STOPPED
        )
        out = []
        for (nid, ref), rows in sorted(grouped.items()):
            cn = self._notices[nid]
            reached = _pg_bool_or(
                (r["state"] in params["reached"]
                 and cn["state"] != "dispatch_expired")
                for r in rows
            )
            any_closed = _pg_bool_or(
                _eval_sql_bool(
                    f"({rr._CLOSED} OR {rr._ENDED_UNKNOWN})",
                    cn=cn, d=r, params=params,
                )
                for r in rows
            )
            all_closed = _pg_bool_and(
                _eval_sql_bool(
                    f"({rr._CLOSED} OR {rr._ENDED_STOPPED} "
                    f"OR {rr._NEVER_SENDS})",
                    cn=cn, d=r, params=params,
                )
                for r in rows
            )
            any_dead = _pg_bool_or(r["state"] == "failed" for r in rows)
            any_unknown = _pg_bool_or(
                _eval_sql_bool(
                    f"({rr._EXHAUSTED} OR {rr._ENDED_UNKNOWN})",
                    cn=cn, d=r, params=params,
                )
                for r in rows
            )
            suppressions = sorted({
                (r.get("detail") or "")
                for r in rows
                if r["state"] == "endpoint_suppressed"
            }) or None
            unknown = sorted({
                r["channel"]
                for r in rows
                if r["channel"] not in params["known"]
            }) or None
            live = _pg_bool_or(
                _eval_sql_bool(live_expr, cn=cn, d=r, params=params)
                for r in rows
            )
            no_phone = _pg_bool_or(
                _eval_sql_bool(
                    rr._NO_PHONE_AT_THE_SEND, cn=cn, d=r, params=params
                )
                for r in rows
            )
            withdrawn_unsent = bool(
                _pg_bool_or(
                    _eval_sql_bool(
                        rr._WITHDRAWN_UNSENT, cn=cn, d=r, params=params
                    )
                    for r in rows
                )
            ) and bool(
                _pg_bool_and(
                    _eval_sql_bool(
                        rr._NO_ATTEMPT_ROW, cn=cn, d=r, params=params
                    )
                    for r in rows
                )
            )
            out.append((
                nid, ref, reached, any_closed, all_closed, any_dead,
                any_unknown, suppressions, unknown, live, no_phone,
                withdrawn_unsent,
            ))
        return out

    def fetchone(self):
        return self._last[0] if self._last else None

    def fetchall(self):
        return list(self._last)


class _SqlEvalConn:
    closed = False

    def __init__(self, *, notices, deliveries, high_need_by_notice):
        self.cur = _SqlEvalCursor(
            notices=notices,
            deliveries=deliveries,
            high_need_by_notice=high_need_by_notice,
        )

    def cursor(self):
        return self.cur


def _row(member_ref, channel, state, *, detail=None, attempt_count=1,
         accepted_minutes_ago=None, resend_sealed=False, notice_id=NOTICE_ID):
    return {
        "notice_id": notice_id,
        "recipient_ref": member_ref,
        "channel": channel,
        "state": state,
        "detail": detail,
        "attempt_count": attempt_count,
        "accepted_minutes_ago": accepted_minutes_ago,
        "resend_sealed": resend_sealed,
    }


def _derive(cn, deliveries, high_need):
    conn = _SqlEvalConn(
        notices={NOTICE_ID: cn},
        deliveries=deliveries,
        high_need_by_notice={NOTICE_ID: list(high_need.items())},
    )
    got = rr.derive_unreached(conn, tenant_id=TENANT_ID, notice_id=NOTICE_ID)
    return {
        r["member_ref"]: (r["reason"], r["high_need"])
        for r in got
    }, conn


class EndedNoticeUnknownLegs872Test(unittest.TestCase):
    # ── M1 & M2 · F1a / F1b: ambiguous SMS + withdrawn email on ended notice ─
    def test_M1_M2_ambiguous_sms_beside_withdrawn_email_opens_outcome_unknown(
            self):
        """F1a (Amy, ordinary) & F1b (Hana, high-need) on an ended ordinary
        notice (`notice_resolved` and `expired`, across urgencies)."""
        for state in ("notice_resolved", "expired"):
            for urgency in ("elevated", "routine", "urgent"):
                with self.subTest(state=state, urgency=urgency):
                    end_detail = (
                        f"held for cascade — notice "
                        f"{'resolved' if state == 'notice_resolved' else 'expired'}"
                        ": never sent — the power is back on"
                    )
                    cn = {
                        "harm_correction": False,
                        "safety_adjacent": False,
                        "urgency": urgency,
                        "state": state,
                    }
                    deliveries = [
                        _row("rr872-amy", "sms", "outcome_ambiguous",
                             attempt_count=1),
                        _row("rr872-amy", "email", "endpoint_suppressed",
                             detail=end_detail, attempt_count=0),
                        _row("rr872-hana", "sms", "outcome_ambiguous",
                             attempt_count=1),
                        _row("rr872-hana", "email", "endpoint_suppressed",
                             detail=end_detail, attempt_count=0),
                        # Control (#871): refused SMS beside withdrawn email.
                        _row("rr872-fay", "sms", "failed",
                             detail="the carrier refused this number",
                             attempt_count=1),
                        _row("rr872-fay", "email", "endpoint_suppressed",
                             detail=end_detail, attempt_count=0),
                    ]
                    listed, _ = _derive(
                        cn,
                        deliveries,
                        {"rr872-amy": False, "rr872-hana": True,
                         "rr872-fay": False},
                    )
                    self.assertEqual(
                        listed,
                        {
                            "rr872-amy": ("outcome_unknown", False),
                            "rr872-hana": ("outcome_unknown", True),
                            "rr872-fay": ("channel_failed", False),
                        },
                    )

    # ── M3 & M4 · F2a / F2b: withdrawn resend (`_RESEND_SEALED`) ────────────
    def test_M3_M4_withdrawn_resend_sealed_opens_outcome_unknown_not_by_count(
            self):
        """F2a (Ivy, ordinary) & F2b (Hal, high-need): a resend queued after
        ambiguity (`_RESEND_SEALED=True`) and withdrawn by an ordinary notice's
        end (`endpoint_suppressed`, `: never sent`) opens `outcome_unknown` —
        keyed on the seal even when `attempt_count` is 0."""
        end_detail = (
            "release refused: frozen — notice resolved: never sent — "
            "the power is back on"
        )
        for urgency in ("elevated", "routine"):
            for attempts in (1, 0):
                with self.subTest(urgency=urgency, attempts=attempts):
                    cn = {
                        "harm_correction": False,
                        "safety_adjacent": False,
                        "urgency": urgency,
                        "state": "notice_resolved",
                    }
                    deliveries = [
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
                    ]
                    listed, _ = _derive(
                        cn,
                        deliveries,
                        {"rr872-ivy": False, "rr872-hal": True},
                    )
                    self.assertEqual(
                        listed,
                        {
                            "rr872-ivy": ("outcome_unknown", False),
                            "rr872-hal": ("outcome_unknown", True),
                        },
                    )

    # ── M5 · W15 SMS-only & S1 Abe/Hugo no-email parity under true word ─────
    def test_M5_sms_only_and_no_email_ambiguous_open_outcome_unknown(self):
        """W15 (`test_confession_told_first.py`): an SMS-only ordinary ended
        notice's ambiguous row opens `outcome_unknown`. S1 parity: Abe
        (ordinary) and Hugo (high-need), whose SMS is `outcome_ambiguous`
        beside `email = no_endpoint`, open under ruling 131's true word
        `outcome_unknown` (not `endpoint_suppressed`)."""
        cn = {
            "harm_correction": False,
            "safety_adjacent": False,
            "urgency": "elevated",
            "state": "notice_resolved",
        }
        deliveries = [
            _row("rr872-solo", "sms", "outcome_ambiguous", attempt_count=1),
            _row("rr872-abe", "sms", "outcome_ambiguous", attempt_count=1),
            _row("rr872-abe", "email", "endpoint_suppressed",
                 detail="no_endpoint", attempt_count=0),
            _row("rr872-hugo", "sms", "outcome_ambiguous", attempt_count=1),
            _row("rr872-hugo", "email", "endpoint_suppressed",
                 detail="no_endpoint", attempt_count=0),
        ]
        listed, _ = _derive(
            cn,
            deliveries,
            {"rr872-solo": False, "rr872-abe": False, "rr872-hugo": True},
        )
        self.assertEqual(
            listed,
            {
                "rr872-solo": ("outcome_unknown", False),
                "rr872-abe": ("outcome_unknown", False),
                "rr872-hugo": ("outcome_unknown", True),
            },
        )

    # ── M6 · R5 ordinary vs high-need split beside a live dispatched email ──
    def test_M6_r5_live_email_waits_for_ordinary_but_not_high_need(self):
        """On an ended ordinary notice, an ambiguous SMS beside a still-live
        `dispatched` email (59 min < 60 min) waits for an ordinary person and
        opens `outcome_unknown` immediately for a high-need person; once the
        email lapses (61 min), the ordinary person opens `outcome_unknown`."""
        cn = {
            "harm_correction": False,
            "safety_adjacent": False,
            "urgency": "elevated",
            "state": "notice_resolved",
        }
        deliveries = [
            _row("rr872-ord-live", "sms", "outcome_ambiguous"),
            _row("rr872-ord-live", "email", "dispatched",
                 accepted_minutes_ago=59),
            _row("rr872-ord-lapsed", "sms", "outcome_ambiguous"),
            _row("rr872-ord-lapsed", "email", "dispatched",
                 accepted_minutes_ago=61),
            _row("rr872-hn-live", "sms", "outcome_ambiguous"),
            _row("rr872-hn-live", "email", "dispatched",
                 accepted_minutes_ago=5),
        ]
        listed, _ = _derive(
            cn,
            deliveries,
            {
                "rr872-ord-live": False,
                "rr872-ord-lapsed": False,
                "rr872-hn-live": True,
            },
        )
        self.assertEqual(
            listed,
            {
                "rr872-ord-lapsed": ("outcome_unknown", False),
                "rr872-hn-live": ("outcome_unknown", True),
            },
        )

    # ── M7 · live notices (`dispatching` / `notice_active`) stay untouched ──
    def test_M7_live_notices_keep_unexhausted_ambiguous_rows_untasked(self):
        """While a notice is still in effect (`dispatching` or `notice_active`),
        neither ordinary nor confession notices close an unexhausted ambiguous
        row (attempt 1, unsealed); an exhausted row (attempt 2 or sealed) still
        closes via `_EXHAUSTED`."""
        for harm in (False, True):
            for state in ("dispatching", "notice_active"):
                with self.subTest(harm=harm, state=state):
                    cn = {
                        "harm_correction": harm,
                        "safety_adjacent": False,
                        "urgency": "elevated",
                        "state": state,
                    }
                    deliveries = [
                        _row("rr872-ord", "sms", "outcome_ambiguous",
                             attempt_count=1),
                        _row("rr872-ord", "email", "queued", attempt_count=0),
                        _row("rr872-hn", "sms", "outcome_ambiguous",
                             attempt_count=1),
                        _row("rr872-hn", "email", "queued", attempt_count=0),
                        _row("rr872-exh", "sms", "outcome_ambiguous",
                             attempt_count=2),
                    ]
                    if not harm:
                        # Non-confession with no_endpoint email beside live
                        # ambiguous SMS stays untasked until ended (#512 F1).
                        deliveries.extend([
                            _row("rr872-abe-live", "sms", "outcome_ambiguous",
                                 attempt_count=1),
                            _row("rr872-abe-live", "email",
                                 "endpoint_suppressed", detail="no_endpoint",
                                 attempt_count=0),
                            _row("rr872-hugo-live", "sms", "outcome_ambiguous",
                                 attempt_count=1),
                            _row("rr872-hugo-live", "email",
                                 "endpoint_suppressed", detail="no_endpoint",
                                 attempt_count=0),
                        ])
                    listed, _ = _derive(
                        cn,
                        deliveries,
                        {
                            "rr872-ord": False,
                            "rr872-hn": True,
                            "rr872-exh": False,
                            "rr872-abe-live": False,
                            "rr872-hugo-live": True,
                        },
                    )
                    self.assertEqual(
                        listed,
                        {"rr872-exh": ("outcome_unknown", False)},
                    )

    # ── M8 · #904 (DD-045) zero-attempt & safety invariants untouched ───────
    def test_M8_dd045_zero_attempt_withdrawn_rows_and_controls_open_nothing(
            self):
        """#904 (DD-045) zero-attempt protection: unsealed withdrawn rows
        NEVER open `outcome_unknown` or `endpoint_suppressed` on ended quiet-
        holdable routine notices, elevated notices, or confessions — even with
        a seat's typed `"delivered first"` reason or a tampered `attempt_count`
        without a resend seal. Reached people, `declaration_revoked` beside
        `failed`, and `channel_failed` priority over `outcome_unknown` hold."""
        # (a) Held routine notice ended before any send attempt (#904, DD-045).
        for state in ("notice_resolved", "expired"):
            with self.subTest(dd045_state=state):
                end_detail = (
                    "held for quiet hours — notice "
                    f"{'resolved' if state == 'notice_resolved' else 'expired'}"
                    ": never sent — cancelled: sms delivered first"
                )
                cn = {
                    "harm_correction": False,
                    "safety_adjacent": False,
                    "urgency": "routine",
                    "state": state,
                }
                deliveries = [
                    # Both channels withdrawn unsent (with tricky typed reason)
                    _row("rr872-bo", "sms", "endpoint_suppressed",
                         detail=end_detail, attempt_count=0),
                    _row("rr872-bo", "email", "endpoint_suppressed",
                         detail=end_detail, attempt_count=0),
                    # Ordinary + high-need with no_endpoint / opted_out beside
                    # withdrawn unsent leg (#904 O3)
                    _row("rr872-ann", "sms", "endpoint_suppressed",
                         detail=end_detail, attempt_count=0),
                    _row("rr872-ann", "email", "endpoint_suppressed",
                         detail="no_endpoint", attempt_count=0),
                    _row("rr872-hn-ann", "sms", "endpoint_suppressed",
                         detail=end_detail, attempt_count=0),
                    _row("rr872-hn-ann", "email", "endpoint_suppressed",
                         detail="opted_out", attempt_count=0),
                    # Tampered attempt_count=2 with NO resend seal -> still 0!
                    _row("rr872-unsealed", "sms", "endpoint_suppressed",
                         detail=end_detail, attempt_count=2,
                         resend_sealed=False),
                ]
                listed, _ = _derive(
                    cn,
                    deliveries,
                    {
                        "rr872-bo": False,
                        "rr872-ann": False,
                        "rr872-hn-ann": True,
                        "rr872-unsealed": True,
                    },
                )
                self.assertEqual(
                    listed, {},
                    f"#904 / DD-045 regression on {state}: {listed}",
                )

        # (b) Ended elevated notice controls: zero-attempt two-channel,
        # reached person, declaration_revoked beside failed (W23), and
        # failed taking priority over outcome_ambiguous.
        cn_elev = {
            "harm_correction": False,
            "safety_adjacent": False,
            "urgency": "elevated",
            "state": "notice_resolved",
        }
        end_elev = "notice resolved: never sent — the outage is over"
        deliveries_elev = [
            _row("rr872-unsent", "sms", "endpoint_suppressed",
                 detail=end_elev, attempt_count=0),
            _row("rr872-unsent", "email", "endpoint_suppressed",
                 detail=end_elev, attempt_count=0),
            _row("rr872-reached", "sms", "gateway_accepted",
                 accepted_minutes_ago=1),
            _row("rr872-reached", "email", "endpoint_suppressed",
                 detail=end_elev, attempt_count=0),
            _row("rr872-gwen", "sms", "failed",
                 detail="carrier refused", attempt_count=1),
            _row("rr872-gwen", "email", "endpoint_suppressed",
                 detail="declaration_revoked", attempt_count=0),
            _row("rr872-dead-and-unk", "sms", "failed",
                 detail="carrier refused", attempt_count=1),
            _row("rr872-dead-and-unk", "email", "outcome_ambiguous",
                 attempt_count=1),
        ]
        listed_elev, _ = _derive(
            cn_elev,
            deliveries_elev,
            {
                "rr872-unsent": True,
                "rr872-reached": True,
                "rr872-gwen": False,
                "rr872-dead-and-unk": False,
            },
        )
        self.assertEqual(
            listed_elev,
            {"rr872-dead-and-unk": ("channel_failed", False)},
        )

        # (c) Ended confession with zero-attempt withdrawn leg still opens
        # nothing (holds `never_sent`), while ended confession with ambiguous
        # or sealed-resend leg still opens `outcome_unknown`.
        cn_conf = {
            "harm_correction": True,
            "safety_adjacent": False,
            "urgency": "elevated",
            "state": "notice_resolved",
        }
        deliveries_conf = [
            _row("rr872-conf-unsent", "sms", "endpoint_suppressed",
                 detail=end_elev, attempt_count=0, resend_sealed=False),
            _row("rr872-conf-amb", "sms", "outcome_ambiguous",
                 attempt_count=1),
            _row("rr872-conf-resend", "sms", "endpoint_suppressed",
                 detail=end_elev, attempt_count=0, resend_sealed=True),
        ]
        listed_conf, _ = _derive(
            cn_conf,
            deliveries_conf,
            {
                "rr872-conf-unsent": False,
                "rr872-conf-amb": False,
                "rr872-conf-resend": False,
            },
        )
        self.assertEqual(
            listed_conf,
            {
                "rr872-conf-amb": ("outcome_unknown", False),
                "rr872-conf-resend": ("outcome_unknown", False),
            },
        )

    # ── M9 · SQL structure, tenancy guard & all 4 #872 marks lifted ─────────
    def test_M9_sql_structure_tenancy_and_all_four_872_marks_lifted(self):
        """Verify `_ENDED_UNKNOWN` and `_ENDED_STOPPED` widen to `_NOTICE_ENDED`
        without `cn.harm_correction`, preserve `_RESEND_SEALED` and
        `_WITHDRAWN_BY_ITS_END`, emit balanced tenant-scoped SQL with all params
        bound, and that all four `#872` marks are lifted from
        `test_withdrawn_fallback_attack_r1.py`."""
        self.assertIn(rr._NOTICE_ENDED, rr._ENDED_UNKNOWN)
        self.assertNotIn("cn.harm_correction", rr._ENDED_UNKNOWN)
        self.assertIn("d.state = 'outcome_ambiguous'", rr._ENDED_UNKNOWN)
        self.assertIn(rr._WITHDRAWN_AT_END, rr._ENDED_UNKNOWN)
        self.assertIn(rr._RESEND_SEALED, rr._ENDED_UNKNOWN)

        self.assertIn(rr._NOTICE_ENDED, rr._ENDED_STOPPED)
        self.assertNotIn("cn.harm_correction", rr._ENDED_STOPPED)
        self.assertIn("d.state = 'outcome_ambiguous'", rr._ENDED_STOPPED)
        self.assertIn(rr._WITHDRAWN_AT_END, rr._ENDED_STOPPED)
        # DD-045 (#904) still depends on `_WITHDRAWN_BY_ITS_END`.
        self.assertIn(rr._WITHDRAWN_BY_ITS_END, rr._WITHDRAWN_UNSENT)

        _, conn = _derive(
            {"harm_correction": False, "safety_adjacent": False,
             "urgency": "elevated", "state": "notice_resolved"},
            [],
            {},
        )
        self.assertTrue(conn.cur.tenant_asserted)
        agg_calls = [
            (sql, params)
            for sql, params in conn.cur.executed
            if "GROUP BY d.notice_id, d.recipient_ref" in sql
        ]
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
        self.assertTrue(
            placeholders.issubset(params.keys()),
            f"unbound SQL params: {placeholders - params.keys()}",
        )
        self.assertIn("WHERE d.tenant_id = %(t)s", sql)

        # All four #872 expectedFailure marks lifted from attack_r1.
        src = ATTACK_R1_PATH.read_text(encoding="utf-8")
        self.assertEqual(
            expected_failures.read_marks(src, ATTACK_R1_REL),
            {},
            "EXPECTED_FAILURE marks remain in "
            "test_withdrawn_fallback_attack_r1.py",
        )
        tree = ast.parse(src, filename=ATTACK_R1_REL)
        methods = {}
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        methods[item.name] = item
        expected_tests = (
            "test_F1a_an_ORDINARY_person_whose_text_is_UNKNOWN_and_whose_email_the_end_withdrew",
            "test_F1b_a_HIGH_NEED_person_whose_text_is_UNKNOWN_and_whose_email_the_end_withdrew",
            "test_F2a_an_ORDINARY_person_whose_RESEND_the_end_withdrew",
            "test_F2b_a_HIGH_NEED_person_whose_RESEND_the_end_withdrew",
        )
        for name in expected_tests:
            self.assertIn(name, methods, f"missing witness {name}")
            decs = [ast.unparse(d) for d in methods[name].decorator_list]
            self.assertFalse(
                any("expectedFailure" in dec for dec in decs),
                f"{name} still carries @unittest.expectedFailure: {decs}",
            )


if __name__ == "__main__":
    unittest.main()
