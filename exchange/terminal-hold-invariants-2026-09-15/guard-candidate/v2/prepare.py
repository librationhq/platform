"""Only fixture imports/lifetimes/discovery; no runtime or assertion changes."""
import ast
from overlay import HERE,TARGET,install
sources=install(baseline=True);source=sources[TARGET].read_text()
text=source.replace('from pathlib import Path\n','')
text=text.replace('from packages.spine.tests.test_console_holds import Holds, TENANT',
    'from packages.spine.tests import test_console_holds as holds_fixture\nfrom packages.spine.tests.test_console_holds import TENANT')
text=text.replace('from packages.spine.tests.test_holds_review import HoldsReview',
    'from packages.spine.tests import test_holds_review as holds_review_fixture')
text=text.replace('from packages.spine.tests.test_notice_action_review import NoticeActionReview',
    'from packages.spine.tests import test_notice_action_review as notice_fixture')
text=text.replace('from packages.spine.tests.test_confession import Confession',
    'from packages.spine.tests import test_confession as correction_fixture')
text=text.replace('HoldsReview.','holds_review_fixture.HoldsReview.').replace('Holds.','holds_fixture.Holds.')
text=text.replace('class NoticeLocks(NoticeActionReview):','''class NoticeLocks(unittest.TestCase):
    setUpClass=classmethod(notice_fixture.NoticeActionReview.setUpClass.__func__)
    tearDownClass=classmethod(notice_fixture.NoticeActionReview.tearDownClass.__func__)
    setUp=notice_fixture.NoticeActionReview.setUp
    _drafted=notice_fixture.NoticeActionReview._drafted
    _sign_in=notice_fixture.NoticeActionReview._sign_in
    _assert_unsigned=notice_fixture.NoticeActionReview._assert_unsigned
    _connection=notice_fixture.NoticeActionReview._connection
    _wait_for_blocker=notice_fixture.NoticeActionReview._wait_for_blocker
    _review=notice_fixture.NoticeActionReview._review
    _body=notice_fixture.NoticeActionReview._body
    _confirm=notice_fixture.NoticeActionReview._confirm
    _count=notice_fixture.NoticeActionReview._count
    _http_wait=notice_fixture.NoticeActionReview._http_wait
''')
text=text.replace('class CorrectionDependency(Confession):','''class CorrectionDependency(unittest.TestCase):
    setUpClass=classmethod(correction_fixture.Confession.setUpClass.__func__)
    tearDownClass=classmethod(correction_fixture.Confession.tearDownClass.__func__)
    _n=0
    _seed_member=correction_fixture.Confession._seed_member
    _a_signed_notice=correction_fixture.Confession._a_signed_notice
    _confession_snapshot=correction_fixture.Confession._confession_snapshot
    _card_counts=correction_fixture.Confession._card_counts
''')
text=text.replace("migration=Path(__file__).parents[3]/'db/migrations/0126_committed_cards_keep_their_holds.sql'",
    "migration=next(path for path in db_util.MIGRATIONS\n                       if path.name=='0126_committed_cards_keep_their_holds.sql')")
# Every test body remains identical except the fixture's migration lookup.
def methods(s):
    return {cls.name+'.'+method.name:method for cls in ast.parse(s).body if isinstance(cls,ast.ClassDef)
            for method in cls.body if isinstance(method,ast.FunctionDef) and method.name.startswith('test_')}
before=methods(source);after=methods(text);assert before.keys()==after.keys() and len(after)==33
for name,node in before.items():
    other=after[name]
    if name.endswith('test_legacy_preflight_refuses_without_rewriting_then_clean_install'):
        node.body=node.body[1:];other.body=other.body[1:]
    assert ast.dump(node)==ast.dump(other),name
path=HERE/'files'/TARGET;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
