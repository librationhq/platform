"""Discriminating insert-time origin witness, under the existing actual app role."""
import hashlib
import json
from uuid import uuid4
import psycopg
from packages.spine.tests.test_fold_receipts import FoldReceipts
from packages.spine.store.fold import _canonical
from packages.spine.store.fold_receipts import FoldBinding,record_outcome

class RetroLink(FoldReceipts):
    def test_event_origin_must_exist_at_event_insertion_not_be_retrofitted(self):
        sid=str(uuid4());actor={'type':'system_job','ref':'fixture.fold'}
        body={'fixture':'chosen future source'}
        envelope={'tenant_id':self.tenant,'seq':1,'card_id':self.card,
                  'literal':'notice.drafted','actor':actor,'payload':body}
        canonical=_canonical(envelope)
        self.assertEqual(self.conn.execute('SELECT current_user,rolbypassrls,rolsuper FROM pg_roles '
            'WHERE rolname=current_user').fetchone(),('spine_app',False,False))
        with self.assertRaises(psycopg.Error):
            with self.conn.transaction():
                eid=self.conn.execute('INSERT INTO spine.events '
                    '(tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash,fold_staging_id) '
                    "VALUES(%s,1,%s,'notice.drafted','system_job','fixture.fold',%s,%s,%s,%s) RETURNING event_id",
                    (self.tenant,self.card,json.dumps(body),canonical,hashlib.sha256(canonical).digest(),sid)).fetchone()[0]
                self.conn.execute('INSERT INTO spine.event_staging '
                    '(tenant_id,staging_id,card_id,literal,payload) VALUES(%s,%s,%s,%s,%s)',
                    (self.tenant,sid,self.card,'notice.drafted',json.dumps({**body,'_actor':actor})))
                with self.conn.cursor() as cur:
                    record_outcome(cur,tenant_id=self.tenant,staging_id=sid,event_id=eid)
                self.conn.execute('UPDATE spine.event_staging SET folded=true WHERE staging_id=%s',(sid,))
        self.assertEqual(self.count('events'),0)
        self.assertEqual(self.count('event_staging_outcomes'),0)
