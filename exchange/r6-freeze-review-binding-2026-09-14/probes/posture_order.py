"""Diagnostic witness for the existing timestamp-first attribution reader."""
import json
import unittest
from pathlib import Path
import psycopg
from packages.spine.tests.test_console_freeze import FreezeRoute,T1
from packages.spine.tests import db_util
from packages.spine.notify.freeze import set_freeze
from packages.spine.console.posture import read_send_posture

class PostureOrder(unittest.TestCase):
    setUpClass=classmethod(FreezeRoute.setUpClass.__func__)
    tearDownClass=classmethod(FreezeRoute.tearDownClass.__func__)
    setUp=FreezeRoute.setUp
    _switch=FreezeRoute._switch

    def test_older_transaction_last_freeze_is_misattributed(self):
        records=[]
        for scope in (T1,None):
            with psycopg.connect(db_util.DSN,autocommit=True) as earlier:
                earlier.execute("SELECT set_config('app.tenant_id',%s,false)",(T1,))
                earlier.execute('BEGIN')
                earlier_start=earlier.execute('SELECT now()').fetchone()[0]
                try:
                    with self.conn.transaction():
                        set_freeze(self.conn,tenant_id=scope,frozen=True,actor_ref='earlier-flip',reason='Fictional earlier stop in the newer transaction.')
                        set_freeze(self.conn,tenant_id=scope,frozen=False,actor_ref='earlier-lift',reason='Fictional lift before the final stop.')
                    set_freeze(earlier,tenant_id=scope,frozen=True,actor_ref='final-flip',reason='Fictional final stop in the older transaction.')
                    earlier.commit()
                    posture=read_send_posture(self.conn,tenant_id=T1).model_dump(mode='json')
                    rows=self.conn.execute("SELECT episode_id,episode_seq,actor_ref,reason,at FROM spine.send_freeze_episodes WHERE scope=%s AND (tenant_id=%s OR %s='global') ORDER BY episode_seq DESC LIMIT 3",('global' if scope is None else 'tenant',T1,'global' if scope is None else 'tenant')).fetchall()
                    self.assertEqual(rows[0][2],'final-flip')
                    self.assertEqual(rows[0][4],earlier_start)
                    self.assertEqual(posture['thrown_by'],'earlier-flip')
                    records.append({'scope':'global' if scope is None else 'tenant','actual_last_episode':{'id':str(rows[0][0]),'seq':rows[0][1],'actor':rows[0][2],'at':rows[0][4].isoformat()},'displayed_posture':posture,'episode_actors_by_descending_insert_order':[row[2] for row in rows]})
                finally:
                    earlier.rollback()
                    set_freeze(self.conn,tenant_id=scope,frozen=False,actor_ref='fixture',reason='End the fictional diagnostic stop.')
        output=Path(__file__).resolve().parents[1]/'posture-order-evidence.json'
        output.write_text(json.dumps(records,indent=2)+'\n')
        print(json.dumps(records,indent=2))

    def test_separate_statement_reader_can_return_a_state_and_actor_that_never_coexisted(self):
        from contextlib import contextmanager
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(T1,))
        set_freeze(self.conn,tenant_id=T1,frozen=True,actor_ref='initial-campus',reason='Fictional initial campus stop.')
        initial=read_send_posture(self.conn,tenant_id=T1).model_dump(mode='json')
        with psycopg.connect(db_util.DSN,autocommit=True) as writer:
            writer.execute("SELECT set_config('app.tenant_id',%s,false)",(T1,))
            fired=[]
            class Cursor:
                def __init__(self,cur):self.cur=cur
                def execute(inner,sql,params=None):
                    if sql.startswith('SELECT last_beat_at') and not fired:
                        fired.append(True)
                        with writer.transaction():
                            set_freeze(writer,tenant_id=None,frozen=True,actor_ref='new-global',reason='Fictional platform stop before the new campus stop.')
                            set_freeze(writer,tenant_id=T1,frozen=False,actor_ref='campus-lift',reason='Fictional intervening campus lift.')
                            set_freeze(writer,tenant_id=T1,frozen=True,actor_ref='new-campus',reason='Fictional new campus stop only under the global stop.')
                    return inner.cur.execute(sql,params)
                def fetchone(inner):return inner.cur.fetchone()
            class Connection:
                @contextmanager
                def cursor(inner):
                    with self.conn.cursor() as cur:yield Cursor(cur)
            try:
                mixed=read_send_posture(Connection(),tenant_id=T1).model_dump(mode='json')
                after=read_send_posture(self.conn,tenant_id=T1).model_dump(mode='json')
                self.assertFalse(initial['frozen_globally']);self.assertEqual(initial['thrown_by'],'initial-campus')
                self.assertFalse(mixed['frozen_globally']);self.assertEqual(mixed['thrown_by'],'new-campus')
                self.assertTrue(after['frozen_globally']);self.assertEqual(after['thrown_by'],'new-global')
                evidence={'initial':initial,'mixed_reader_result':mixed,'after':after,'boundary':'After fence SELECT, before heartbeat SELECT; actual supported writer transaction committed all three flips.'}
                (Path(__file__).resolve().parents[1]/'posture-snapshot-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
                print(json.dumps(evidence,indent=2))
            finally:
                set_freeze(self.conn,tenant_id=T1,frozen=False,actor_ref='fixture',reason='End fictional campus snapshot probe.')
                set_freeze(self.conn,tenant_id=None,frozen=False,actor_ref='fixture',reason='End fictional global snapshot probe.')
