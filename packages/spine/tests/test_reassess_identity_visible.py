"""Unicode visibility at the explicit reassessment identity boundary.

These are pure malformed-row/candidate witnesses, not database ingestion or
RLS evidence. Stored membership constraints and live producers are not altered.
Invisible-only identifiers must refuse; visible identifiers retain their exact
spelling, including case and any adjacent invisible characters.
"""
import unittest
from types import SimpleNamespace

from packages.spine.notify import reassess as product


class ReassessIdentityVisible(unittest.TestCase):
    TENANT_UUID = "00000000-0000-4000-8000-000000002001"
    REFS = ("00000000-0000-4000-8000-000000002002",
            "00000000-0000-4000-8000-000000002003")
    INVISIBLE = ("\u200b", "\u200d", "\ufeff", "\ufeff\u200b\u200d\u3000",
                 "", "  ", "\u3000")

    class Rows:
        """Explicit resolver-return fixture; no SQL or database runs here."""
        def __init__(self, rows, tenant="00000000-0000-4000-8000-000000002001"):
            self.rows = rows
            self.tenant = tenant
            self._one = None

        def execute(self, query, params=None):
            if query == "SELECT spine.current_tenant()":
                self._one = (self.tenant,)

        def fetchone(self):
            return self._one

        def fetchall(self):
            return self.rows

    def _approved(self, members):
        return product._approved_people(
            self.Rows(list(zip(self.REFS, members))), tenant_id=self.TENANT_UUID,
            traces=[{"reason_refs": [ref], "reason_count": 1}
                    for ref in self.REFS[:len(members)]], count=len(members))

    @staticmethod
    def _candidate(members):
        return product._candidate_people({
            "audience": SimpleNamespace(people=tuple(
                SimpleNamespace(member_ref=member) for member in members)),
            "recipient_count": len(members)})

    def test_approved_invisible_only_identity_refuses_without_values(self):
        for member in self.INVISIBLE:
            with self.subTest(codepoints=tuple(map(ord, member))):
                with self.assertRaises(ValueError) as caught:
                    self._approved((member,))
                self.assertEqual(str(caught.exception),
                    "approved audience identity evidence is unavailable or inconsistent")

    def test_candidate_invisible_only_identity_refuses_without_values(self):
        for member in self.INVISIBLE:
            with self.subTest(codepoints=tuple(map(ord, member))):
                with self.assertRaises(ValueError) as caught:
                    self._candidate((member,))
                self.assertEqual(str(caught.exception),
                    "candidate audience identity evidence is unavailable or inconsistent")

    def test_approved_visible_identities_keep_exact_spelling(self):
        for members in (("Member-a", "member-a"),
                        ("member-a", "member-a\u200b"),
                        ("\ufeffMember-a\u200d", " Member-a ")):
            with self.subTest(members=members):
                self.assertEqual(self._approved(members), set(members))

    def test_candidate_visible_identities_keep_exact_spelling(self):
        for members in (("Member-a", "member-a"),
                        ("member-a", "member-a\u200b"),
                        ("\ufeffMember-a\u200d", " Member-a ")):
            with self.subTest(members=members):
                self.assertEqual(self._candidate(members), set(members))
