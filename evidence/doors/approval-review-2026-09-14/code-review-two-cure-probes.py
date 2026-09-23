"""Independent review probes; fictional data; isolated worker required."""
import os, sys, unittest, hashlib, json, uuid
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from pathlib import Path
sys.path.insert(0, '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
assert os.environ.get('SPINE_TEST_WORKER') == '24131'
from packages.spine.tests import test_approval_review as approval_fixture
from packages.spine.tests import test_console_instruction as f
from packages.spine.notify import compose
from packages.spine.store.fold import fold_staging
from psycopg import sql

class IndependentProbes(unittest.TestCase):
    setUpClass = classmethod(approval_fixture.ApprovalReview.setUpClass.__func__)
    tearDownClass = classmethod(approval_fixture.ApprovalReview.tearDownClass.__func__)
    setUp = approval_fixture.ApprovalReview.setUp
    _drafted = approval_fixture.ApprovalReview._drafted
    _sign_in = approval_fixture.ApprovalReview._sign_in
    _review = approval_fixture.ApprovalReview._review
    _approve = approval_fixture.ApprovalReview._approve
    _assert_unsigned = approval_fixture.ApprovalReview._assert_unsigned
    _sign = approval_fixture.ApprovalReview._sign
    _connection = approval_fixture.ApprovalReview._connection

    def test_mutable_terms_require_fresh_review(self):
        for column,value in [('owner_ref','dean-rivera'),('urgency','critical'),
                             ('expiry','2027-01-01T00:00:00+00:00'),('safety_adjacent',True)]:
            with self.subTest(column=column):
                card, notice = self._drafted()
                self._sign_in()
                review=self._review(notice)
                self.conn.execute(sql.SQL('UPDATE spine.notices SET {}=%s WHERE tenant_id=%s AND notice_id=%s').format(sql.Identifier(column)),(value,f.T1,notice))
                response=self._approve(notice,review)
                self.assertEqual(response.status_code,409,response.text)
                self._assert_unsigned(card,notice)
                fresh=self._review(notice)
                self.assertNotEqual(fresh['commitment'],review['commitment'])
                self.assertEqual(self._approve(notice,fresh).status_code,200)

    def test_event_and_retained_approval_reconstruct_review_commitment(self):
        card,notice=self._drafted()
        self._sign_in()
        review=self._review(notice)
        self.assertEqual(self._approve(notice,review).status_code,200)
        folded=fold_staging(self.conn,tenant_id=f.T1)
        self.assertEqual(folded['quarantined'],0,folded)
        payload=self.conn.execute("SELECT payload FROM spine.events WHERE tenant_id=%s AND card_id=%s AND literal='notice.approved'",(f.T1,card)).fetchone()[0]
        artifact,digest,opening=self.conn.execute('SELECT artifact,snapshot_digest,review_opening FROM spine.approvals WHERE approval_id=%s',(payload['approval_id'],)).fetchone()
        self.assertNotIn('artifact',payload['review_terms'])
        self.assertNotIn('snapshot_digest',payload['review_terms'])
        self.assertNotIn('opening',payload['review_terms'])
        reconstructed={**payload['review_terms'],'artifact':artifact,'snapshot_digest':bytes(digest).hex()}
        wire=json.dumps(reconstructed,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
        commitment=hashlib.sha256(b'libration/approval-review/commitment/v1\0'+bytes(opening)+wire).hexdigest()
        self.assertEqual(commitment,payload['review_commitment'])
        self.assertEqual(commitment,review['commitment'])
        from packages.spine.notify.approval_review import safe_view
        self.assertEqual(safe_view(artifact),review['view'])
        import hmac
        expected_opening=hmac.new(b'test-session-secret',b'libration/approval-review/opening/v1\0'+wire,hashlib.sha256).digest()
        self.assertEqual(bytes(opening),expected_opening)
        for key in ('criteria_trace','sample','sample_suppressed','snapshot_digest','opening'):
            self.assertNotIn(key,review)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.schema_migrations WHERE version='0124'").fetchone()[0],1)

    def test_disclosed_old_opening_cannot_forge_review_for_another_input(self):
        first_card,first_notice=self._drafted()
        self._sign_in()
        first=self._review(first_notice)
        self.assertEqual(self._approve(first_notice,first).status_code,200)
        opening=self.conn.execute('SELECT review_opening FROM spine.approvals WHERE tenant_id=%s AND card_id=%s',(f.T1,first_card)).fetchone()[0]
        card,notice=self._drafted()
        from packages.spine.approval_lock import locked_notice
        from packages.spine.notify.token import snapshot_commitment
        with locked_notice(self.conn,tenant_id=f.T1,notice_id=notice) as terms:
            snapshot=self.conn.execute(compose.NEWEST_SNAPSHOT,(f.T1,card,False)).fetchone()[0]
            artifact=compose.rendering_artifact(self.conn,tenant_id=f.T1,snapshot_id=str(snapshot),notice_id=notice)
            full={'format':'notice-approval-review/v1',**terms,'approver_ref':f.SEAT,'artifact':artifact,'snapshot_digest':snapshot_commitment(self.conn,tenant_id=f.T1,snapshot_id=str(snapshot)).hex()}
        guessed=json.dumps(full,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
        forged=hashlib.sha256(b'libration/approval-review/commitment/v1\0'+bytes(opening)+guessed).hexdigest()
        response=self._approve(notice,{'commitment':forged})
        self.assertEqual(response.status_code,409,response.text)
        self._assert_unsigned(card,notice)
        fresh=self._review(notice)
        self.assertNotEqual(fresh['commitment'],forged)
        self.assertEqual(self._approve(notice,fresh).status_code,200)

    def test_outer_transaction_can_rollback_successful_approval(self):
        card,notice=self._drafted()
        self._sign_in()
        review=self._review(notice)
        with self.assertRaisesRegex(RuntimeError,'outer act failed'):
            with self.conn.transaction():
                self._sign(self.conn,notice,review)
                raise RuntimeError('outer act failed')
        self._assert_unsigned(card,notice)

    def test_concurrent_signatures_create_one_permanent_approval(self):
        card,notice=self._drafted()
        self._sign_in()
        review=self._review(notice)
        barrier=Barrier(2)
        def sign():
            with self._connection() as conn:
                barrier.wait(5)
                try: return ('signed',self._sign(conn,notice,review))
                except ValueError as e: return ('refused',str(e))
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs=[pool.submit(sign) for _ in range(2)]
            outcomes=[j.result(timeout=10)[0] for j in jobs]
        self.assertCountEqual(outcomes,['signed','refused'])
        for table in ('approvals','event_staging'):
            extra=" AND literal='notice.approved'" if table=='event_staging' else ''
            count=self.conn.execute(f'SELECT count(*) FROM spine.{table} WHERE tenant_id=%s AND card_id=%s'+extra,(f.T1,card)).fetchone()[0]
            self.assertEqual(count,1,(table,count))

    def test_review_read_has_no_business_row_writes_and_public_shape_stays_restrained(self):
        card,notice=self._drafted()
        self._sign_in()
        tables=('approvals','notices','impact_snapshots','event_staging','audiences','events')
        def counts():
            return {t:self.conn.execute(f'SELECT count(*) FROM spine.{t}').fetchone()[0] for t in tables}
        before=counts()
        self._review(notice)
        self.assertEqual(counts(),before)
        self.client.cookies.clear()
        public=self.client.get(f'/api/console/cards/{card}/notices').json()
        encoded=json.dumps(public)
        for key in ('criteria_trace','sample_suppressed','snapshot_digest','review_commitment'):
            self.assertNotIn(key,encoded)

    def test_existing_foreign_notice_and_missing_id_return_identical_404(self):
        t2='00000000-0000-4000-8000-000000024131'
        self.conn.execute("INSERT INTO spine.tenants (tenant_id,slug,display_name,synthetic) VALUES (%s,'review-foreign','Review Campus',true)",(t2,))
        card=str(self.conn.execute("INSERT INTO spine.cards (tenant_id,base) VALUES (%s,'triaged') RETURNING card_id",(t2,)).fetchone()[0])
        self.conn.execute('INSERT INTO spine.audiences (tenant_id,card_id,audience_idx) VALUES (%s,%s,0)',(t2,card))
        notice=str(self.conn.execute("INSERT INTO spine.notices (tenant_id,card_id,audience_idx,owner_ref) VALUES (%s,%s,0,'review-operator') RETURNING notice_id",(t2,card)).fetchone()[0])
        self._sign_in()
        foreign=self.client.get(f'/api/console/notices/{notice}/approval-review')
        absent=self.client.get(f'/api/console/notices/{uuid.uuid4()}/approval-review')
        self.assertEqual(foreign.status_code,404,foreign.text)
        self.assertEqual(foreign.content,absent.content)

if __name__=='__main__': unittest.main(verbosity=2)
