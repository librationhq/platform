"""Bounded R6 notice review preconditions on real fictional PostgreSQL."""
import unittest
from packages.spine.tests import test_approval_review as approval_fixture

class NoticeActionReview(unittest.TestCase):
    setUpClass = classmethod(approval_fixture.ApprovalReview.setUpClass.__func__)
    tearDownClass = classmethod(approval_fixture.ApprovalReview.tearDownClass.__func__)
    setUp = approval_fixture.ApprovalReview.setUp
    _drafted = approval_fixture.ApprovalReview._drafted
    _sign_in = approval_fixture.ApprovalReview._sign_in
    _type = approval_fixture.ApprovalReview._type
    def _assert_unsigned(self, card, notice):
        source = self.__dict__.get('correction_sources', {}).get(card)
        if source is None:
            return approval_fixture.ApprovalReview._assert_unsigned(self, card, notice)
        self.assertEqual(self.conn.execute(
            'SELECT state,approval_id FROM spine.notices WHERE notice_id=%s',
            (notice,)).fetchone(), ('draft', None))
        # A real correction fixture already has its source approval. No new
        # approval or staging row may accompany this refused correction.
        self.assertEqual(self.conn.execute(
            'SELECT approval_id FROM spine.approvals WHERE card_id=%s',
            (card,)).fetchall(), [(source[1],)])
        self.assertEqual(self.conn.execute(
            "SELECT payload->>'notice_id' FROM spine.event_staging WHERE card_id=%s AND literal='notice.approved'",
            (card,)).fetchall(), [(source[0],)])

    def test_artifact_only_cannot_approve_without_reviewed_reason_and_actor(self):
        card, notice = self._drafted()
        self._sign_in()
        artifact = self.client.get(f"/api/console/notices/{notice}/approval-review")
        self.assertEqual(artifact.status_code, 200, artifact.text)
        response = self.client.post(f"/api/console/notices/{notice}/approve",
            json={"reason":"A reason never reviewed.",
                  "review_commitment":artifact.json()["commitment"]})
        self.assertEqual(response.status_code, 422, response.text)
        self._assert_unsigned(card, notice)

    _connection = approval_fixture.ApprovalReview._connection
    _wait_for_blocker = approval_fixture.ApprovalReview._wait_for_blocker
    _seal = approval_fixture.ApprovalReview._seal

    def _review(self, notice, act='approve', reason='  Reviewed the exact proposal.  '):
        suffix = 'approval-review' if act == 'approve' else 'reject-review'
        response = self.client.post(f'/api/console/notices/{notice}/{suffix}', json={'reason':reason})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _body(self, review, act='approve', **changes):
        body = dict(reason=review['reason'], review_commitment=review['commitment'])
        if act == 'approve':
            body.update(review_commitment=review['approval']['commitment'], action_commitment=review['commitment'])
        return dict(body, **changes)

    def _confirm(self, notice, review, act='approve', **changes):
        return self.client.post(f'/api/console/notices/{notice}/{act}', json=self._body(review,act,**changes))

    def _count(self, card, literal):
        return self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s AND literal=%s',
                                 (card,literal)).fetchone()[0]

    def test_both_preparations_are_read_only_and_final_attribution_is_exact(self):
        from packages.spine.tests import test_console_instruction as f
        from packages.spine.notify.approval_review import safe_view
        for act in ('approve','reject'):
            with self.subTest(act=act):
                card, notice = self._drafted()
                identity = self._sign_in().json()
                review = self._review(notice,act)
                self.assertEqual(review['actor'],identity)
                self.assertEqual(review['reason'],'  Reviewed the exact proposal.  ')
                self._assert_unsigned(card,notice)
                if act == 'reject':
                    self.assertEqual(review['recorded_reason'],'Reviewed the exact proposal.')
                    self.assertEqual(set(review['words']),{'source','body','refusal','instruction'})
                    self.assertEqual(set(review),{'format','notice','words','actor','reason','recorded_reason','commitment'})
                    self.assertNotIn('recipient_count',review['notice'])
                result=self._confirm(notice,review,act)
                self.assertEqual(result.status_code,200,result.text)
                self.assertEqual(result.json()['approved_by' if act=='approve' else 'rejected_by'],identity['handle'])
                self.assertEqual(self._confirm(notice,review,act).status_code,409)
                self.assertEqual(self._count(card,'notice.approved' if act=='approve' else 'notice.rejected'),1)
                if act=='approve':
                    row=self.conn.execute('SELECT reason,artifact,review_opening FROM spine.approvals WHERE tenant_id=%s AND card_id=%s',
                                          (f.T1,card)).fetchone()
                    self.assertEqual(row[0],review['reason']); self.assertEqual(safe_view(row[1]),review['approval']['view'])
                    self.assertEqual(len(row[2]),32)
                else:
                    row=self.conn.execute("SELECT payload FROM spine.event_staging WHERE card_id=%s AND literal='notice.rejected'",(card,)).fetchone()[0]
                    self.assertEqual(row['reason'],review['recorded_reason'])
                    self.assertEqual(row['_actor'],{'type':'human','ref':identity['handle']})
                    self.assertEqual(result.json()['held_rows_withdrawn'],0)

    def test_missing_and_tampered_reason_or_token_cannot_record_either_act(self):
        for act in ('approve','reject'):
            card,notice=self._drafted();self._sign_in();review=self._review(notice,act)
            response=self.client.post(f'/api/console/notices/{notice}/{act}',json={'reason':review['reason']})
            self.assertEqual(response.status_code,422,response.text)
            changes=[{'reason':review['reason'].strip()},{'reason':'Different reason.'},{'review_commitment':'0'*64}]
            if act=='approve': changes.append({'action_commitment':'0'*64})
            for change in changes:
                self.assertEqual(self._confirm(notice,review,act,**change).status_code,409)
            self._assert_unsigned(card,notice)

    def test_refusal_available_without_assessment_or_rendering_and_binds_hidden_selection(self):
        from unittest.mock import patch
        from packages.spine.console import notice_read
        from psycopg.types.json import Jsonb
        card,notice=self._drafted();self._sign_in()
        self.conn.execute('UPDATE spine.notices SET harm_correction=true WHERE notice_id=%s',(notice,))
        with patch.object(notice_read,'render_body',side_effect=ValueError('Fictional rendering unavailable.')):
            review=self._review(notice,'reject','  Unable to issue these words.  ')
            self.assertIsNone(review['words']['body'])
            self.assertEqual(review['words']['refusal'],'Fictional rendering unavailable.')
            self.conn.execute('UPDATE spine.notices SET template_slots=%s WHERE notice_id=%s',
                              (Jsonb({'unrenderable':'different hidden raw selection'}),notice))
            fresh=self._review(notice,'reject',review['reason'])
            self.assertEqual({k:v for k,v in review.items() if k!='commitment'},
                             {k:v for k,v in fresh.items() if k!='commitment'})
            self.assertNotEqual(review['commitment'],fresh['commitment'])
            self.assertEqual(self._confirm(notice,review,'reject').status_code,409)
            self.assertEqual(self._confirm(notice,fresh,'reject').status_code,200)
        self.assertEqual(self._count(card,'notice.rejected'),1)

    def test_refusal_uses_existing_missing_selection_representation(self):
        card,notice=self._drafted();self._sign_in()
        self.conn.execute('UPDATE spine.notices SET template_release=NULL,template_id=NULL,template_slots=NULL,harm_correction=true WHERE notice_id=%s',(notice,))
        review=self._review(notice,'reject')
        self.assertIsNone(review['words']['body']);self.assertIsNotNone(review['words']['refusal'])
        self.assertEqual(self._confirm(notice,review,'reject').status_code,200)
        self.assertEqual(self._count(card,'notice.rejected'),1)

    def test_public_notice_state_and_instruction_changes_require_new_review(self):
        for act in ('approve','reject'):
            card,notice=self._drafted();self._sign_in()
            for sql in ("state='pending_approval'", "owner_ref='grounds-night'", "instruction='Use the north entrance.'", "expiry='2026-10-01T00:00:00Z'"):
                review=self._review(notice,act)
                self.conn.execute(f'UPDATE spine.notices SET {sql} WHERE notice_id=%s',(notice,))
                self.assertEqual(self._confirm(notice,review,act).status_code,409)
            fresh=self._review(notice,act)
            self.assertEqual(self._confirm(notice,fresh,act).status_code,200)

    def test_full_actor_changes_and_rotation_refuse_old_reviews(self):
        import os
        from unittest.mock import patch
        from packages.spine.api import session
        from packages.spine.tests import test_console_instruction as f
        for act in ('approve','reject'):
            card,notice=self._drafted();self._sign_in();review=self._review(notice,act)
            self._sign_in(handle='ops-lead')
            self.assertEqual(self._confirm(notice,review,act).status_code,409)
            self._sign_in()
            old=self.conn.execute('SELECT display_name FROM spine.operators WHERE operator_id=%s',(review['actor']['operator_id'],)).fetchone()[0]
            self.conn.execute("UPDATE spine.operators SET display_name='Renamed Fictional Seat' WHERE operator_id=%s",(review['actor']['operator_id'],))
            try:self.assertEqual(self._confirm(notice,review,act).status_code,409)
            finally:self.conn.execute('UPDATE spine.operators SET display_name=%s WHERE operator_id=%s',(old,review['actor']['operator_id']))
            campus=self.conn.execute('SELECT display_name FROM spine.tenants WHERE tenant_id=%s',(f.T1,)).fetchone()[0]
            self.conn.execute("UPDATE spine.tenants SET display_name='Fictional Renamed Campus' WHERE tenant_id=%s",(f.T1,))
            try:self.assertEqual(self._confirm(notice,review,act).status_code,409)
            finally:self.conn.execute('UPDATE spine.tenants SET display_name=%s WHERE tenant_id=%s',(campus,f.T1))
            with patch.dict(os.environ,SPINE_SESSION_SECRET='rotated-fictional-key'):
                self.client.cookies.clear();self.client.cookies.set(session.SESSION_COOKIE,session.mint_token(review['actor']['operator_id'],f.T1))
                self.assertEqual(self._confirm(notice,review,act).status_code,409)
            self._assert_unsigned(card,notice)

    def _http_wait(self, notice, act, review, blocker, *, expires=False, phase='final', changed=None):
        from concurrent.futures import ThreadPoolExecutor
        from contextlib import contextmanager
        from threading import Event
        import time
        from unittest.mock import patch
        from fastapi.testclient import TestClient
        from packages.spine.api import console_api,session
        from packages.spine.api.app import app
        cookie=dict(self.client.cookies); entered=Event(); opened=[]; clock=[time.time()]
        original_conn=console_api.tenant_connection;original_verify=session._verify_token
        @contextmanager
        def connection(*args):
            with original_conn(*args) as conn:
                opened.append(conn);entered.set();yield conn
        def verify(token):
            with patch.object(session.time,'time',return_value=clock[0]):return original_verify(token)
        def send():
            with TestClient(app,cookies=cookie) as client:
                suffix='approval-review' if act=='approve' else 'reject-review'
                if phase=='get':return client.get(f'/api/console/notices/{notice}/approval-review')
                return client.post(f'/api/console/notices/{notice}/{act if phase=="final" else suffix}',
                    json=self._body(review,act) if phase=='final' else {'reason':review['reason']})
        with ThreadPoolExecutor(max_workers=1) as pool, patch.object(console_api,'tenant_connection',connection),patch.object(session,'_verify_token',side_effect=verify):
            future=pool.submit(send)
            try:
                self.assertTrue(entered.wait(5));self._wait_for_blocker(opened[0],blocker)
                if expires:clock[0]+=session.SESSION_TTL_SECONDS+1
                if changed:changed()
            finally:blocker.commit()
            return future.result(timeout=8)

    def test_session_expiry_after_notice_lock_in_get_prepare_and_final(self):
        for act,phase in (('approve','get'),('approve','prepare'),('approve','final'),('reject','prepare'),('reject','final')):
            with self.subTest(act=act,phase=phase):
                card,notice=self._drafted();self._sign_in();review=self._review(notice,act)
                with self._connection() as blocker:
                    blocker.execute('BEGIN');blocker.execute('SELECT 1 FROM spine.notices WHERE notice_id=%s FOR UPDATE',(notice,))
                    response=self._http_wait(notice,act,review,blocker,expires=True,phase=phase)
                self.assertEqual(response.status_code,401,response.text);self._assert_unsigned(card,notice)

    def test_actor_disabled_or_renamed_while_waiting_and_valid_wait_control(self):
        for act,change in (('approve','disabled'),('reject','disabled'),('approve','renamed'),('reject','renamed'),('approve','none'),('reject','none')):
            with self.subTest(act=act,change=change):
                card,notice=self._drafted();self._sign_in();review=self._review(notice,act)
                actor=review['actor'];old=actor['display_name']
                with self._connection() as blocker:
                    blocker.execute('BEGIN')
                    clause="active=false" if change=='disabled' else "display_name='Fictional Changed Seat'" if change=='renamed' else 'active=active'
                    blocker.execute(f'UPDATE spine.operators SET {clause} WHERE operator_id=%s',(actor['operator_id'],))
                    response=self._http_wait(notice,act,review,blocker)
                try:
                    self.assertEqual(response.status_code,401 if change=='disabled' else 409 if change=='renamed' else 200,response.text)
                    if change!='none':self._assert_unsigned(card,notice)
                finally:self.conn.execute('UPDATE spine.operators SET active=true,display_name=%s WHERE operator_id=%s',(old,actor['operator_id']))

    def test_session_expiry_after_approval_parent_fk_lock(self):
        card,notice=self._drafted();self._sign_in();review=self._review(notice)
        with self._connection() as blocker:
            blocker.execute('BEGIN');blocker.execute('SELECT 1 FROM spine.cards WHERE card_id=%s FOR UPDATE',(card,))
            response=self._http_wait(notice,'approve',review,blocker,expires=True)
        self.assertEqual(response.status_code,401,response.text);self._assert_unsigned(card,notice)

    def test_new_same_count_assessment_refuses_outer_review(self):
        card,notice=self._drafted();self._sign_in();review=self._review(notice)
        newer=self._seal(self.conn,card)
        self.assertEqual(newer['recipient_count'],review['approval']['view']['recipient_count'])
        self.assertEqual(self._confirm(notice,review).status_code,409)
        self._assert_unsigned(card,notice)

    def test_concurrent_duplicate_final_records_one_act_only(self):
        from concurrent.futures import ThreadPoolExecutor
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        for act in ('approve','reject'):
            card,notice=self._drafted();self._sign_in();review=self._review(notice,act);cookie=dict(self.client.cookies)
            def send(_):
                with TestClient(app,cookies=cookie) as client:return client.post(f'/api/console/notices/{notice}/{act}',json=self._body(review,act))
            with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(send,range(2)))
            self.assertEqual(sorted(r.status_code for r in results),[200,409],[r.text for r in results])
            self.assertEqual(self._count(card,'notice.approved' if act=='approve' else 'notice.rejected'),1)

    def test_event_failure_rolls_back_both_http_business_acts(self):
        import psycopg
        for act in ('approve','reject'):
            card,notice=self._drafted();self._sign_in();review=self._review(notice,act)
            self.conn.execute("CREATE OR REPLACE FUNCTION pg_temp.fail_notice_event() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.literal IN ('notice.approved','notice.rejected') THEN RAISE EXCEPTION 'fictional notice staging failure'; END IF; RETURN NEW; END $$")
            self.conn.execute('CREATE TRIGGER notice_action_failure BEFORE INSERT ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION pg_temp.fail_notice_event()')
            try:
                with self.assertRaises(psycopg.errors.RaiseException):self._confirm(notice,review,act)
                self._assert_unsigned(card,notice);self.assertEqual(self._count(card,'notice.rejected'),0)
            finally:self.conn.execute('DROP TRIGGER notice_action_failure ON spine.event_staging')

    def _correction(self):
        from packages.spine.notify.compose import compose_notice
        from packages.spine.notify.confession import mint_correction_audience
        from packages.spine.tests import test_console_instruction as f
        card, source = self._drafted()
        self._sign_in()
        original = self._review(source)
        result = self._confirm(source, original)
        self.assertEqual(result.status_code, 200, result.text)
        approval = self.conn.execute('SELECT approval_id FROM spine.notices WHERE notice_id=%s', (source,)).fetchone()[0]
        self.__dict__.setdefault('correction_sources', {})[card] = (source, approval)
        # Explicit fictional nomination through the real source-capture path.
        # This fixture does not claim the human nomination/reopen journey.
        mint_correction_audience(self.conn, tenant_id=f.T1, card_id=card,
            corrected_notice_id=source, harmed_recipients=[f'in-{card[:8]}-0'])
        notice = compose_notice(self.conn, tenant_id=f.T1, card_id=card,
            audience_idx=0, owner_ref='ops-lead', entities=['space-instr-1'],
            urgency='urgent', harm_correction=True, safety_adjacent=True)
        return card, notice

    def _freeze(self, conn, frozen, tenant_id):
        from packages.spine.notify.freeze import set_freeze
        set_freeze(conn,actor_ref='fictional-freeze-seat',reason='Fictional concurrency exercise.',frozen=frozen,tenant_id=tenant_id)

    def _open_switch(self, tenant_id):
        if tenant_id is None:
            frozen=self.conn.execute("SELECT (value->>'frozen')::boolean FROM spine.send_policy WHERE policy_key='global_send_freeze'").fetchone()[0]
        else:
            row=self.conn.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant_id,)).fetchone()
            frozen=bool(row and row[0])
        if frozen:self._freeze(self.conn,False,tenant_id)

    def test_correction_freeze_versions_and_absence_are_bound_but_ordinary_refusal_stay_available(self):
        from packages.spine.tests import test_console_instruction as f
        for scope in (f.T1,None):
            self._open_switch(scope)
            card,notice=self._correction();review=self._review(notice)
            self._freeze(self.conn,True,scope)
            try:
                self.assertEqual(self._confirm(notice,review).status_code,409)
                ordinary_card,ordinary=self._drafted()
                ordinary_review=self._review(ordinary)
                self.assertEqual(self._confirm(ordinary,ordinary_review).status_code,200)
                refusal=self._review(notice,'reject')
                self.assertIsNotNone(refusal['commitment'])
            finally:self._open_switch(scope)
            self.assertEqual(self._confirm(notice,review).status_code,409)
            self._assert_unsigned(card,notice)
            current=self._review(notice)
            self.assertEqual(self._confirm(notice,current).status_code,200)

    def test_direct_correction_signature_waits_for_same_campus_and_global_freeze_winner(self):
        from concurrent.futures import ThreadPoolExecutor
        from packages.spine.notify import compose
        from packages.spine.tests import test_console_instruction as f
        for scope in (f.T1,None):
            self._open_switch(scope);card,notice=self._correction()
            with self._connection() as writer,self._connection() as signer:
                with ThreadPoolExecutor(max_workers=1) as pool:
                    writer.execute('BEGIN');self._freeze(writer,True,scope)
                    signing=pool.submit(compose.record_approval,signer,tenant_id=f.T1,notice_id=notice,approver_ref=f.SEAT,reason='Exact synthetic correction signature.')
                    try:self._wait_for_blocker(signer,writer)
                    finally:writer.commit()
                    with self.assertRaisesRegex(ValueError,'send FREEZE'):signing.result(timeout=8)
            self._assert_unsigned(card,notice);self._open_switch(scope)

    def test_direct_correction_winner_blocks_own_and_global_freeze_but_not_other_campus(self):
        import uuid
        from concurrent.futures import ThreadPoolExecutor
        from packages.spine.notify import compose
        from packages.spine.tests import test_console_instruction as f
        other=str(uuid.uuid4())
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
            (other,'notice-freeze-'+other,'Fictional Other Campus'))
        # The new campus initially has no switch row. Its first freeze must
        # still be independent of this campus's correction.
        for scope in (f.T1,None):
            self._open_switch(scope);card,notice=self._correction()
            with self._connection() as signer,self._connection() as writer,self._connection() as foreign:
                with ThreadPoolExecutor(max_workers=2) as pool:
                    signer.execute('BEGIN')
                    compose.record_approval(signer,tenant_id=f.T1,notice_id=notice,approver_ref=f.SEAT,reason='Exact synthetic correction signature.')
                    freezing=pool.submit(self._freeze,writer,True,scope)
                    try:
                        self._wait_for_blocker(writer,signer)
                        foreign.execute("SELECT set_config('app.tenant_id',%s,false)",(other,))
                        other_frozen=foreign.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s',(other,)).fetchone()
                        independent=pool.submit(self._freeze,foreign,not bool(other_frozen and other_frozen[0]),other)
                        independent.result(timeout=3)
                    finally:signer.commit()
                    freezing.result(timeout=8)
            self.assertEqual(self._count(card,'notice.approved'),2);self._open_switch(scope)

    def test_absent_campus_switch_is_serialized_against_first_freeze_insert(self):
        import uuid
        from packages.spine.notify.freeze import lock_correction_freeze
        # A fresh tenant has no campus switch: shared coordination still
        # excludes its first INSERT, without inventing an open row.
        tenant=str(uuid.uuid4())
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
            (tenant,'notice-absence-'+tenant,'Fictional Absent Switch Campus'))
        from concurrent.futures import ThreadPoolExecutor
        with self._connection() as reader,self._connection() as writer:
            reader.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,))
            writer.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,))
            reader.execute('BEGIN')
            with reader.cursor() as cur:lock_correction_freeze(cur,tenant)
            self.assertIsNone(reader.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone())
            with ThreadPoolExecutor(max_workers=1) as pool:
                moving=pool.submit(self._freeze,writer,True,tenant)
                try:self._wait_for_blocker(writer,reader)
                finally:reader.commit()
                moving.result(timeout=8)
            self.assertTrue(writer.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone()[0])

    def test_session_expiry_after_correction_freeze_coordination_wait(self):
        from packages.spine.notify.freeze import lock_freeze_scope
        from packages.spine.tests import test_console_instruction as f
        card,notice=self._correction();review=self._review(notice)
        for scope in (None,f.T1):
            with self._connection() as blocker:
                blocker.execute('BEGIN')
                with blocker.cursor() as cur:lock_freeze_scope(cur,scope)
                response=self._http_wait(notice,'approve',review,blocker,expires=True)
            self.assertEqual(response.status_code,401,response.text)
            self._sign_in()
        self._assert_unsigned(card,notice)
