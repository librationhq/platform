"""Independent finite challenges; explicit fixture states are not workflows."""
import ast,json,unittest
from copy import deepcopy
from pathlib import Path
from uuid import uuid4
from packages.spine.tests import test_correction_origin as support
from packages.spine.notify import confession
from packages.spine.notify.compose import compose_notice,record_approval,rendering_artifact,artifact_hash
from packages.spine.notify.lifecycle import withdraw_from_approved_notice
from packages.spine.notify.token import commit_fields
T=support.T

class IndependentOrigin(unittest.TestCase):
    setUpClass=classmethod(support.CorrectionOrigin.setUpClass.__func__)
    tearDownClass=classmethod(support.CorrectionOrigin.tearDownClass.__func__)
    _n=0
    _seed_member=support.CorrectionOrigin._seed_member
    _a_signed_notice=support.CorrectionOrigin._a_signed_notice
    _mint_counts=support.CorrectionOrigin._mint_counts
    source=support.CorrectionOrigin.source
    mint=support.CorrectionOrigin.mint
    approve=support.CorrectionOrigin.approve
    artifact=support.CorrectionOrigin.artifact
    end=support.CorrectionOrigin.end
    reopen_fixture=support.CorrectionOrigin.reopen_fixture
    connection=support.CorrectionOrigin.connection
    background=support.CorrectionOrigin.background
    wait_blocked=support.CorrectionOrigin.wait_blocked

    def test_equal_legacy_source_artifacts_do_not_collapse_distinct_source_obligations(self):
        card,first,old,person=self.source()
        self.conn.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES(%s,%s,29)',(T,card))
        second=compose_notice(self.conn,tenant_id=T,card_id=card,audience_idx=29,
            owner_ref='ops-lead',entities=['space-corr-1'])
        record_approval(self.conn,tenant_id=T,notice_id=second,approver_ref='fictional-operator',reason='Independent source approval.')
        self.assertEqual(self.artifact(first)[1],self.artifact(second)[1])
        a=self.mint(card,first,person);b=self.mint(card,second,person)
        rows=self.conn.execute('SELECT snapshot_id,correction_source_notice_id,correction_source_approval_id,correction_source_snapshot_id,correction_source_audience_idx FROM spine.impact_snapshots WHERE snapshot_id=ANY(%s::uuid[]) ORDER BY snapshot_id',([a,b],)).fetchall()
        byid={str(row[0]):row[1:] for row in rows}
        self.assertEqual(str(byid[a][0]),first);self.assertEqual(str(byid[b][0]),second)
        self.assertNotEqual(byid[a][1],byid[b][1]);self.assertEqual(str(byid[a][2]),old);self.assertEqual(str(byid[b][2]),old)
        self.assertEqual((byid[a][3],byid[b][3]),(0,29))
        before=self._mint_counts(card)
        with self.assertRaisesRegex(ValueError,'own requested snapshot'):self.approve(card,a)
        self.assertEqual(self._mint_counts(card),before)
        target=self.approve(card,b);artifact,_=self.artifact(target)
        self.assertEqual(artifact['correction_origin']['source_notice_id'],second)
        self.assertEqual(artifact['correction_origin']['source_audience_idx'],29)
        self.assertEqual(artifact['correction_origin']['anchor_audience_idx'],30)

    def test_unrelated_withdrawal_does_not_poison_origin_but_malformed_matching_one_refuses_whole(self):
        card,source,_,person=self.source();snapshot=self.mint(card,source,person)
        withdraw_from_approved_notice(self.conn,tenant_id=T,notice_id=source,actor_ref='fictional-operator',reason='Withdraw the original.')
        unrelated={'notice_id':str(uuid4()),'from_state':'approved','superseded_approval_id':str(uuid4()),'actor_ref':'fictional-other','reason':None,'_actor':{'type':'system_job','ref':'fictional-worker'}}
        self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'notice.withdrawn',%s)",(T,card,json.dumps(unrelated)))
        self.assertIsInstance(self.approve(card,snapshot),str)
        broken=self.conn.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='notice.withdrawn' AND payload->>'notice_id'=%s",(T,card,source)).fetchone()[0]
        broken=deepcopy(broken);broken['reason']=[]
        self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'notice.withdrawn',%s)",(T,card,json.dumps(broken)))
        before=self._mint_counts(card)
        with self.assertRaisesRegex(ValueError,'no matching approved-side withdrawal'):self.approve(card,snapshot)
        self.assertEqual(self._mint_counts(card),before)

    def test_c1b_rechecks_not_campus_origin_after_waiting_for_parent(self):
        card,source,_,person=self.source();self.end(source);self.reopen_fixture(card)
        snapshot=self.mint(card,source,person);blocker=self.connection();worker=self.connection();before=self._mint_counts(card)
        with blocker.transaction():
            blocker.execute("UPDATE spine.cards SET prior_terminal='closed_not_campus' WHERE tenant_id=%s AND card_id=%s",(T,card))
            thread,values=self.background(lambda:self.approve(card,snapshot,conn=worker));self.wait_blocked(worker)
        thread.join(10);self.assertFalse(thread.is_alive())
        self.assertIsInstance(values[0],ValueError);self.assertIn('not-campus closure',str(values[0]))
        self.assertEqual(self._mint_counts(card),before)

    def test_actual_legacy_function_and_versioned_hash_remain_distinct_for_every_origin_field(self):
        card,source,_,person=self.source();snapshot=self.mint(card,source,person);notice=self.approve(card,snapshot)
        artifact,digest=self.artifact(notice)
        root=Path(__file__).resolve().parents[3]
        original=root/'packages/spine/notify/compose.py'
        tree=ast.parse(original.read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='artifact_hash')
        ns={'commit_fields':commit_fields,'json':json};exec(compile(ast.Module(body=[node],type_ignores=[]),str(original),'exec'),ns)
        legacy={k:v for k,v in artifact.items() if k not in ('artifact_format','correction_origin')}
        self.assertEqual(artifact_hash(legacy),ns['artifact_hash'](legacy))
        self.assertNotEqual(artifact_hash(legacy),bytes(digest))
        for field,value in artifact['correction_origin'].items():
            with self.subTest(field=field):
                changed=deepcopy(artifact)
                changed['correction_origin'][field]=value+1 if type(value) is int else str(uuid4())
                self.assertNotEqual(artifact_hash(changed),bytes(digest))
        bad=deepcopy(artifact);bad['correction_origin']['anchor_audience_idx']=True
        with self.assertRaises(ValueError):artifact_hash(bad)
        bad=deepcopy(artifact);bad['correction_origin']['source_notice_id']=bad['correction_origin']['source_notice_id'].upper()
        if bad['correction_origin']!=artifact['correction_origin']:
            with self.assertRaisesRegex(ValueError,'canonical typed'):artifact_hash(bad)
