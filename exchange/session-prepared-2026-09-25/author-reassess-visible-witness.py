*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,time
s=Path(__file__).parent
w=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
base='b7f67b8a6a5f91b23826306ae8e1ca43da71e095'
old='425afb52904cb20c3d80e78440d21ded4b5e44f3'
out=s/'reassess-visible-root';out.mkdir(exist_ok=False)
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
def mutate(*a):return subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]',*a],capture_output=True,text=True,check=True)
assert git('rev-parse','HEAD').strip()==old and not git('status','--porcelain')
assert '## PR-68 ' in Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/PRESUMED_RULINGS.md').read_text()
mutate('switch','-c','codex/reassess-visible-identity-root',base)
path='packages/spine/tests/test_reassess_identity_visible.py'
assert not (w/path).exists()
(w/path).write_text('''"""Unicode visibility at the explicit reassessment identity boundary.

These are pure malformed-row/candidate witnesses, not database ingestion or
RLS evidence. Stored membership constraints and live producers are not altered.
Invisible-only identifiers must refuse; visible identifiers retain their exact
spelling, including case and any adjacent invisible characters.
"""
import unittest
from types import SimpleNamespace

from packages.spine.notify import reassess as product


class ReassessIdentityVisible(unittest.TestCase):
    TENANT = "00000000-0000-4000-8000-000000002001"
    REFS = ("00000000-0000-4000-8000-000000002002",
            "00000000-0000-4000-8000-000000002003")
    INVISIBLE = ("\\u200b", "\\u200d", "\\ufeff", "\\ufeff\\u200b\\u200d\\u3000",
                 "", "  ", "\\u3000")

    class Rows:
        """Explicit resolver-return fixture; no SQL or database runs here."""
        def __init__(self, rows):
            self.rows = rows

        def execute(self, query, params):
            pass

        def fetchall(self):
            return self.rows

    def _approved(self, members):
        return product._approved_people(
            self.Rows(list(zip(self.REFS, members))), tenant_id=self.TENANT,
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
                        ("member-a", "member-a\\u200b"),
                        ("\\ufeffMember-a\\u200d", " Member-a ")):
            with self.subTest(members=members):
                self.assertEqual(self._approved(members), set(members))

    def test_candidate_visible_identities_keep_exact_spelling(self):
        for members in (("Member-a", "member-a"),
                        ("member-a", "member-a\\u200b"),
                        ("\\ufeffMember-a\\u200d", " Member-a ")):
            with self.subTest(members=members):
                self.assertEqual(self._candidate(members), set(members))
''')
message=out/'witness-commit-message.txt'
message.write_text('test: pin invisible-only reassessment identity refusal\n\nAdd pure boundary regressions for invisible-only identifiers and exact visible spelling. These fixtures do not assert database ingestion or RLS behavior. Existing tests remain unchanged.\n\nLanding-Basis: unattended · ruling100, PR68 · witnesses before repair, independent review owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
mutate('add','--',path);result=mutate('commit','-F',str(message));(out/'witness-commit.stdout').write_text(result.stdout)
head=git('rev-parse','HEAD').strip()
args=['python3','-B','-m','unittest','-v','packages.spine.tests.test_reassess_identity_visible','packages.spine.tests.test_reason_visible.NoGateMayGoBackToStrip']
tick=time.monotonic();run=subprocess.run(args,cwd=w,text=True,capture_output=True,timeout=60)
(out/'red.stdout').write_text(run.stdout);(out/'red.stderr').write_text(run.stderr)
receipt={'base':base,'test_commit':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'command':args,'exit':run.returncode,'wall_seconds':time.monotonic()-tick,'at':datetime.now(timezone.utc).isoformat(),'numstat':git('diff','--numstat',base,head),'scope':'Pure boundary tests plus unchanged incumbent AST guard; no DB/Docker or live ingestion claim.'}
(out/'red.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2));print(run.stderr)
assert run.returncode==1 and 'FAILED (failures=9)' in run.stderr
assert not git('status','--porcelain')
