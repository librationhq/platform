"""Offline unit witnesses for #872 and #904 in `notify/restore_reach.py`.

Drives `derive_unreached` directly through a fake connection/cursor (no DB)
to verify both the SQL predicates (`_ENDED_UNKNOWN`, `_ENDED_STOPPED`,
`_UNSENT_BY_ITS_END`) and the candidate/reason decision logic across:
  * #872: ended ordinary notices whose leg is `outcome_ambiguous` or withdrawn
    at the end with a standing `delivery.resent_on_ambiguity` seal;
  * #904: ended non-confession notices whose sendable leg was withdrawn unsent
    beside a mint `no_endpoint`/`opted_out` leg, plus the controls that must
    still task or refuse (confessions, dispatched email, no sendable leg at
    all, unknown suppression detail, ghost recipient).

All identifiers are fictional.
"""
import unittest

from packages.spine.notify import restore_reach as rr

T1 = "00000000-0000-0000-0000-000000000001"
N1 = "11111111-1111-1111-1111-111111111111"


class _FakeCursor:
    """Minimal psycopg-like cursor serving `derive_unreached`'s queries."""

    def __init__(self, *, delivery_rows, high_need_rows):
        self._delivery_rows = delivery_rows
        self._high_need_rows = high_need_rows
        self._last = []
        self.queries = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql, params=None):
        self.queries.append((sql, params))
        if "spine.current_tenant()" in sql:
            self._last = [(T1,)]
        elif "FROM spine.send_policy" in sql:
            self._last = [
                ("channel_timeout_sms", {"minutes": 30}),
                ("channel_timeout_email", {"minutes": 60}),
                ("restore_reach_opens_at_timeout", {"immediate": True}),
                ("high_need_pages_at_timeout", {"immediate": True}),
            ]
        elif "n.state = 'dispatch_expired'" in sql:
            self._last = []
        elif "FROM spine.delivery_projections" in sql:
            self._last = list(self._delivery_rows)
        elif "FROM spine.notices n" in sql and "inclusion_traces" in sql:
            self._last = list(self._high_need_rows)
        else:
            raise AssertionError(f"unexpected SQL: {sql}")

    def fetchone(self):
        return self._last[0] if self._last else None

    def fetchall(self):
        return list(self._last)


class _FakeConn:
    closed = False

    def __init__(self, cursor):
        self._cursor = cursor

    def cursor(self):
        return self._cursor


class RestoreReachEndedNoticeUnitTest(unittest.TestCase):
    def _derive(self, delivery_rows, *, high=(), present=None):
        members = present if present is not None else {
            row[1] for row in delivery_rows
        }
        high_set = set(high)
        traces = [(m, m in high_set, True) for m in sorted(members)]
        cur = _FakeCursor(delivery_rows=delivery_rows, high_need_rows=traces)
        out = rr.derive_unreached(_FakeConn(cur), tenant_id=T1, notice_id=N1)
        return out, cur

    def test_ended_unknown_and_stopped_predicates_cover_every_ended_notice(self):
        """#872: `_ENDED_UNKNOWN` and `_ENDED_STOPPED` read `_NOTICE_ENDED`
        directly rather than restricting `outcome_ambiguous` and withdrawn
        resends to `cn.harm_correction`."""
        self.assertTrue(
            rr._ENDED_UNKNOWN.startswith("(" + rr._NOTICE_ENDED + " AND "),
            f"_ENDED_UNKNOWN is still confined to confessions: "
            f"{rr._ENDED_UNKNOWN!r}",
        )
        self.assertIn("d.state = 'outcome_ambiguous'", rr._ENDED_UNKNOWN)
        self.assertIn(rr._WITHDRAWN_BY_ITS_END, rr._ENDED_UNKNOWN)
        self.assertIn(rr._RESEND_SEALED, rr._ENDED_UNKNOWN)
        self.assertTrue(
            rr._ENDED_STOPPED.startswith("(" + rr._NOTICE_ENDED + " AND "),
            f"_ENDED_STOPPED is still confined to confessions: "
            f"{rr._ENDED_STOPPED!r}",
        )
        self.assertIn("d.state = 'outcome_ambiguous'", rr._ENDED_STOPPED)
        self.assertIn(rr._WITHDRAWN_BY_ITS_END, rr._ENDED_STOPPED)
        # confessions retain `_WITHDRAWN_AT_END` compatibility
        self.assertIn("cn.harm_correction", rr._ENDED_UNKNOWN)
        self.assertIn("cn.harm_correction", rr._ENDED_STOPPED)

    def test_unsent_by_its_end_predicate_guards_against_resend_seal(self):
        """#904: `_UNSENT_BY_ITS_END` requires an ended notice, the end's own
        withdrawal mark, and NO resend seal."""
        self.assertTrue(hasattr(rr, "_UNSENT_BY_ITS_END"),
                        "_UNSENT_BY_ITS_END predicate is missing")
        self.assertIn(rr._NOTICE_ENDED, rr._UNSENT_BY_ITS_END)
        self.assertIn(rr._WITHDRAWN_BY_ITS_END, rr._UNSENT_BY_ITS_END)
        self.assertIn("NOT " + rr._RESEND_SEALED, rr._UNSENT_BY_ITS_END)

    def test_derive_selects_ended_unsent_column_and_skips_unsent_suppressions(
            self):
        """#904: when an ended routine (non-overriding) non-confession notice
        withdrew her sendable leg unsent beside `no_endpoint`/`opted_out`,
        neither ordinary nor high-need is tasked (`no_phone` is always False
        on a routine non-safety-adjacent notice)."""
        rows = [
            # (nid, member, reached, any_closed, all_closed, any_dead,
            #  any_unknown, suppressions, unknown, live, no_phone,
            #  ended_unsent)
            (N1, "u-ann", False, False, True, False, False,
             ["no_endpoint", "notice resolved: never sent — done"],
             None, False, False, True),
            (N1, "u-hal", False, False, True, False, False,
             ["no_endpoint", "notice resolved: never sent — done"],
             None, False, False, True),
            (N1, "u-nell", False, False, True, False, False,
             ["no_endpoint", "notice resolved: never sent — done"],
             None, False, False, True),
            (N1, "u-opt", False, False, True, False, False,
             ["opted_out", "notice expired: never sent"],
             None, False, False, True),
        ]
        out, cur = self._derive(rows, high={"u-hal", "u-nell"})
        self.assertEqual(out, [], "unsent ended-notice people were tasked")
        select_sql = next(
            sql for sql, _ in cur.queries
            if "FROM spine.delivery_projections" in sql
        )
        self.assertIn("NOT bool_or(cn.harm_correction)", select_sql)
        self.assertIn(rr._UNSENT_BY_ITS_END, select_sql)

    def test_overriding_ended_unsent_no_phone_tasks_high_need_not_ordinary(
            self):
        """Founder Decision #937 (`test_F2` / #868): on an overriding
        non-confession notice (`no_phone=True`) whose immediate email stayed
        queued and was withdrawn when the notice ended (`notice_resolved` or
        `expired`), a high-need recipient with no phone is still tasked and
        paged (`endpoint_suppressed`, `high_need=True`), while an ordinary
        recipient in the same shape stays untasked."""
        rows = [
            # overriding notice resolved before email sent:
            (N1, "u-hn-resolved", False, False, True, False, False,
             ["no_endpoint", "notice resolved: never sent — done"],
             None, False, True, True),
            (N1, "u-ord-resolved", False, False, True, False, False,
             ["no_endpoint", "notice resolved: never sent — done"],
             None, False, True, True),
            # overriding notice expired before email sent:
            (N1, "u-hn-expired", False, False, True, False, False,
             ["no_endpoint", "notice expired: never sent"],
             None, False, True, True),
            (N1, "u-ord-expired", False, False, True, False, False,
             ["no_endpoint", "notice expired: never sent"],
             None, False, True, True),
        ]
        out, _ = self._derive(rows, high={"u-hn-resolved", "u-hn-expired"})
        got = {r["member_ref"]: (r["reason"], r["high_need"]) for r in out}
        self.assertEqual(got, {
            "u-hn-resolved": ("endpoint_suppressed", True),
            "u-hn-expired": ("endpoint_suppressed", True),
        })

    def test_controls_still_task_when_not_ended_unsent(self):
        """#904 controls: confession (ended_unsent=False), elevated no-phone
        whose email was dispatched (ended_unsent=False), and a person with no
        sendable leg at all (ended_unsent=False) all keep their tasks; an
        ended unknown leg beside `no_endpoint` opens `outcome_unknown`."""
        rows = [
            # confession or no-sendable-leg or F2 (dispatched email):
            (N1, "u-confess", False, False, False, False, False,
             ["no_endpoint", "notice resolved: never sent — ended"],
             None, False, False, False),
            (N1, "u-f2", False, False, False, False, False,
             ["no_endpoint"], None, True, True, False),
            (N1, "u-una", False, False, True, False, False,
             ["no_endpoint"], None, False, False, False),
            # #872: ended unknown SMS beside no_endpoint email -> outcome_unknown
            (N1, "u-abe", False, True, True, False, True,
             ["no_endpoint"], None, False, False, False),
            (N1, "u-hugo", False, True, True, False, True,
             ["no_endpoint"], None, False, False, False),
        ]
        out, _ = self._derive(rows, high={"u-f2", "u-hugo"})
        got = {r["member_ref"]: (r["reason"], r["high_need"]) for r in out}
        self.assertEqual(got, {
            "u-confess": ("endpoint_suppressed", False),
            "u-f2": ("endpoint_suppressed", True),
            "u-una": ("endpoint_suppressed", False),
            "u-abe": ("outcome_unknown", False),
            "u-hugo": ("outcome_unknown", True),
        })

    def test_unknown_suppression_and_ghost_still_refuse_on_ended_unsent(self):
        """#904 safety controls: an unknown suppression word or ghost member
        beside a withdrawn unsent leg still refuses loudly."""
        unknown_row = [(
            N1, "u-bad", False, False, False, False, False,
            ["quarantined", "notice resolved: never sent — done"],
            None, False, False, True,
        )]
        with self.assertRaises(rr.UnknownSuppressionReason):
            self._derive(unknown_row)

        ghost_row = [(
            N1, "u-ghost", False, False, True, False, False,
            ["no_endpoint", "notice resolved: never sent — done"],
            None, False, False, True,
        )]
        with self.assertRaises(rr.UnclassifiablePerson):
            self._derive(ghost_row, present=set())


if __name__ == "__main__":
    unittest.main()
