*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast
w=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
p=w/'packages/spine/tests/test_reassess_identity.py';before=p.read_text()
assert 'class IdentityEvidenceBoundary' not in before
more='''
    def test_another_cards_approval_is_not_this_notices_baseline(self):
        case, other = self._make(), self._make()
        self.conn.execute("UPDATE spine.notices SET approval_id=%s WHERE "
                          "tenant_id=%s AND notice_id=%s",
                          (other["approval"], T1, case["notice"]))
        before = self.conn.execute("SELECT count(*) FROM spine.impact_snapshots "
                                  "WHERE tenant_id=%s AND card_id=%s", (T1, case["card"])).fetchone()[0]
        with self.assertRaisesRegex(ValueError, "approved baseline binding"):
            self._reassess(case)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.impact_snapshots "
                         "WHERE tenant_id=%s AND card_id=%s", (T1, case["card"])).fetchone()[0], before)
        self.assertEqual(self.conn.execute("SELECT state,approval_id::text FROM spine.notices "
                         "WHERE tenant_id=%s AND notice_id=%s", (T1, case["notice"])).fetchone(),
                         ("approved", str(other["approval"])))


class IdentityEvidenceBoundary(unittest.TestCase):
    """Pure malformed-input contracts; explicit rows, not organic acquisition.

    The row fixture keeps duplicate source rows. Real SQL tenant/card behavior
    is exercised separately above; this fixture does not prove database RLS.
    """
    A = "00000000-0000-4000-8000-000000001001"
    B = "00000000-0000-4000-8000-000000001002"

    class Rows:
        def __init__(self, rows):
            self.rows = rows
            self.queries = []

        def execute(self, query, params):
            self.queries.append((query, params))

        def fetchall(self):
            return self.rows

    def _trace(self, *refs):
        return {"reason_refs": list(refs), "reason_count": len(refs)}

    def test_ambiguous_missing_and_inconsistent_history_cannot_be_a_known_set(self):
        good = self._trace(self.A)
        cases = [
            (None, 1, [(self.A, "member-a")]),
            ([], 1, []),
            ([good], True, [(self.A, "member-a")]),
            ([good], -1, [(self.A, "member-a")]),
            ([{}], 1, []),
            ([self._trace()], 1, []),
            ([self._trace("not-a-uuid")], 1, []),
            ([{"reason_refs": [self.A], "reason_count": True}], 1, []),
            ([{"reason_refs": [self.A], "reason_count": 2}], 1, []),
            ([good], 1, []),  # missing or foreign-only reference
            ([good], 1, [(self.A, "member-a"), (self.A, "member-a")]),
            ([good], 1, [(self.A, "member-a"), (self.A, "member-b")]),
            ([self._trace(self.A, self.B)], 1,
             [(self.A, "member-a"), (self.B, "member-b")]),
            ([good, self._trace(self.B)], 2,
             [(self.A, "member-a"), (self.B, "member-a")]),
            ([good], 1, [(self.A, "")]),
        ]
        for idx, (traces, count, rows) in enumerate(cases):
            with self.subTest(case=idx), self.assertRaisesRegex(
                    ValueError, "approved audience identity"):
                product._approved_people(self.Rows(rows), tenant_id=T1,
                                         traces=traces, count=count)

    def test_known_empty_repeated_reasons_and_exact_case_keep_their_meanings(self):
        empty = self.Rows([])
        self.assertEqual(product._approved_people(empty, tenant_id=T1, traces=[], count=0), set())
        self.assertEqual(empty.queries, [])
        rows = self.Rows([(self.A, "Member-a"), (self.B, "Member-a")])
        self.assertEqual(product._approved_people(
            rows, tenant_id=T1, traces=[self._trace(self.A, self.A, self.B)], count=1),
            {"Member-a"})
        self.assertEqual(product._approved_people(
            self.Rows([(self.A, "Member-a"), (self.B, "member-a")]), tenant_id=T1,
            traces=[self._trace(self.A), self._trace(self.B)], count=2),
            {"Member-a", "member-a"})

    def test_candidate_unknown_duplicates_and_wrong_counts_refuse(self):
        from types import SimpleNamespace
        person = lambda ref: SimpleNamespace(member_ref=ref)
        for people, count in ((None, 0), ((person("a"),), True),
                              ((person("a"),), 2), ((person("a"), person("a")), 2),
                              ((person(""),), 1), ((person(1),), 1)):
            with self.subTest(count=count, people=people), self.assertRaisesRegex(
                    ValueError, "candidate audience identity"):
                product._candidate_people({"audience": SimpleNamespace(people=people),
                                           "recipient_count": count})
        self.assertEqual(product._candidate_people(
            {"audience": SimpleNamespace(people=()), "recipient_count": 0}), set())
        self.assertEqual(product._candidate_people(
            {"audience": SimpleNamespace(people=(person("A"), person("a"))),
             "recipient_count": 2}), {"A", "a"})
'''
p.write_text(before+more)
assert ast.parse(p.read_text())
print('Appended one real malformed-binding witness and three pure evidence-boundary methods; original real-case methods retained byte-for-byte.')
