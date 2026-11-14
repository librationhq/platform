"""Fictional graph compilation: the DB, not a supplied safe flag, publishes.

These tests provision isolated software seats and fixture publication permits.
They establish neither two humans nor permission for a canonical T3 release.
"""
import copy
import json
import unittest
import uuid

import psycopg
from psycopg import sql

from packages.spine.tests import db_util
from packages.spine import graph_pipeline as pipeline
from packages.spine.route.resolve import _release_in_force

TENANT = db_util.TENANT
ONTOLOGY = 'synthetic-campus-ontology/v0'


def documents(revision='1', label='Aspen Hall'):
    def doc(key, kind, sections):
        return {'key': key, 'revision': revision, 'kind': kind,
                'valid_until': '2030-01-01T00:00:00Z', 'sections': [{'name': name, 'page': page, 'rows': rows}
                             for name, page, rows in sections]}
    return [
        doc('facilities', 'space_asset_inventory', [
            ('buildings', 1, [{'id': 'bldg-aspen', 'name': label}]),
            ('spaces', 2, [{'id': 'space-lobby', 'name': 'Lobby', 'building_id': 'bldg-aspen'}]),
            ('assets', 3, [{'id': 'asset-lift', 'name': 'Lift', 'space_id': 'space-lobby'}])]),
        doc('organization', 'org_chart', [
            ('units', 1, [{'id': 'unit-access', 'name': 'Access'}]),
            ('desks', 2, [{'id': 'desk-access', 'name': 'Access desk', 'unit_id': 'unit-access'},
                          {'id': 'desk-backup', 'name': 'Backup desk', 'unit_id': 'unit-access'}])]),
        doc('response', 'sla', [
            ('service_levels', 4, [{'id': 'policy-access', 'name': 'Access response',
                'ack_minutes': {'emergency': 5, 'urgent': 15, 'normal': 120},
                'sla_minutes': {'emergency': 30, 'urgent': 240, 'normal': 1440}}]),
            ('duty_schedule', 5, [{'desk_id': desk, 'policy_id': 'policy-access', 'window': 'business_hours'}
                                  for desk in ('desk-access', 'desk-backup')])]),
        doc('shops', 'shop_assignments', [
            ('responsibilities', 6, [{'asset_id': 'asset-lift', 'desk_id': 'desk-access',
                'issue_class': 'access.vertical_transport', 'backup_desk_id': 'desk-backup',
                'escalation_desk_id': 'desk-backup'}])]),
        doc('access-plan', 'ada_transition_plan', [
            ('accessible_routes', 7, [{'id': 'route-lobby', 'name': 'Lobby route',
                'from_space': 'space-lobby', 'to_space': 'space-lobby'}])])]


def provision_task(conn, label, prefix='fixture_graph'):
    principal = prefix + '_' + label
    conn.execute(sql.SQL('CREATE ROLE {} NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEROLE NOCREATEDB').format(sql.Identifier(principal)))
    conn.execute(sql.SQL('GRANT USAGE ON SCHEMA spine,graph_build TO {}').format(sql.Identifier(principal)))
    conn.execute(sql.SQL('GRANT EXECUTE ON FUNCTION spine.current_tenant() TO {}').format(sql.Identifier(principal)))
    for signature in ('coverage_tasks(uuid,uuid)','task_context(uuid,uuid,uuid)','disposition(uuid,uuid,uuid,text)','task_preflight(uuid,uuid,uuid,uuid,text,uuid)'):
        conn.execute(sql.SQL('GRANT EXECUTE ON FUNCTION graph_build.' + signature + ' TO {}').format(sql.Identifier(principal)))
    op = str(conn.execute("INSERT INTO spine.operators (tenant_id,handle,display_name,password_hash) SELECT %s,%s,%s,password_hash FROM spine.operators WHERE tenant_id=%s ORDER BY handle LIMIT 1 RETURNING operator_id", (TENANT,prefix+'-'+label,'Fictional task '+label,TENANT)).fetchone()[0])
    conn.execute("INSERT INTO spine.graph_authorities (tenant_id,operator_id,principal,purpose,side,sections,authority_ref,valid_until) VALUES (%s,%s,%s,'owned_task',NULL,'[]','isolated task-only fixture',now()+interval '1 day')",(TENANT,op,principal))
    return op


def provision(conn, prefix='fixture_graph'):
    operators = {}
    for side in ('campus', 'libration'):
        principal = prefix + '_' + side
        conn.execute(sql.SQL('CREATE ROLE {} NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEROLE NOCREATEDB').format(sql.Identifier(principal)))
        conn.execute(sql.SQL('GRANT USAGE ON SCHEMA spine, graph_build TO {}').format(sql.Identifier(principal)))
        conn.execute(sql.SQL('GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA graph_build TO {}').format(sql.Identifier(principal)))
        operator = conn.execute('SELECT operator_id FROM spine.operators WHERE tenant_id=%s ORDER BY handle LIMIT 1 OFFSET %s',
                                     (TENANT, 0 if side == 'campus' else 1)).fetchone()[0]
        if prefix != 'fixture_graph':
            operator=conn.execute("INSERT INTO spine.operators (tenant_id,handle,display_name,password_hash) SELECT %s,%s,'Independent fictional race reviewer',password_hash FROM spine.operators WHERE tenant_id=%s AND operator_id=%s RETURNING operator_id",(TENANT,prefix+'-'+side,TENANT,operator)).fetchone()[0]
        operators[side] = str(operator)
        conn.execute('INSERT INTO spine.graph_authorities (tenant_id, operator_id, principal, side, sections, authority_ref, valid_until) VALUES (%s,%s,%s,%s,%s,%s,now()+interval \'1 day\')',
                          (TENANT, operator, principal, side, json.dumps(['*']), 'isolated fixture authority'))
    operators['owner'] = provision_task(conn,'owner',prefix)
    operators['next'] = provision_task(conn,'next',prefix)
    conn.execute('INSERT INTO spine.graph_coverage_policies (tenant_id, version, owner_operator, next_operator) SELECT %s,coalesce(max(version),0)+1,%s,%s FROM spine.graph_coverage_policies WHERE tenant_id=%s',
                      (TENANT, operators['owner'], operators['next'],TENANT))
    return operators


class Compilation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.tx = self.conn.transaction(force_rollback=True)
        self.tx.__enter__()
        self.conn.execute("SELECT set_config('app.tenant_id', %s, true)", (TENANT,))
        self.operators = provision(self.conn)

    def tearDown(self):
        self.conn.execute('RESET SESSION AUTHORIZATION')
        self.tx.__exit__(None, None, None)

    def as_seat(self, side, call, *args, **kwargs):
        self.conn.execute(sql.SQL('SET SESSION AUTHORIZATION {}').format(sql.Identifier(getattr(self,'prefix','fixture_graph') + '_' + side)))
        try:
            return call(self.conn, tenant_id=TENANT, operator_id=self.operators[side], *args, **kwargs)
        finally:
            self.conn.execute('RESET SESSION AUTHORIZATION')

    def prepare(self, docs=None, predecessor=None):
        return self.as_seat('campus', pipeline.prepare, documents=docs or documents(),
                            ontology_release=ONTOLOGY, predecessor=predecessor)

    def ratify(self, candidate):
        for section in candidate['sections']:
            for side in ('campus', 'libration'):
                self.as_seat(side, pipeline.ratify, candidate_id=candidate['candidate_id'],
                             section=section['id'], candidate_digest=candidate['digest'],
                             section_digest=section['digest'], reason='Reviewed the fictional source and extracted claims.')

    def permit(self, candidate):
        return str(self.conn.execute('INSERT INTO spine.graph_publication_permits (tenant_id, candidate_id, candidate_digest, authority_ref, control_digest, valid_until) VALUES (%s,%s,%s,%s,%s,now()+interval \'1 hour\') RETURNING permit_id',
            (TENANT, candidate['candidate_id'], candidate['digest'], 'isolated fixture only; no canonical T3 authority', 'a' * 64)).fetchone()[0])

    def publication_args(self,candidate,permit):
        expected=dict(candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit)
        ready=self.as_seat('campus',pipeline.coverage_readiness,**expected)
        if 'publication' in ready:
            return dict(coverage_policy_id=str(uuid.uuid4()),owner_receipt=str(uuid.uuid4()),next_receipt=str(uuid.uuid4()))
        receipts=[self.as_seat(side,pipeline.task_preflight,coverage_policy_id=ready['policy_id'],**expected) for side in ('owner','next')]
        return dict(coverage_policy_id=ready['policy_id'],owner_receipt=receipts[0],next_receipt=receipts[1])

    def publish(self, candidate, permit):
        args=self.publication_args(candidate,permit)
        return self.as_seat('campus', pipeline.publish, candidate_id=candidate['candidate_id'],
                            candidate_digest=candidate['digest'], permit_id=permit,**args)

    def fixture_watch(self):
        row=self.conn.execute("SELECT version,value->'minutes' FROM spine.send_policy WHERE policy_key='waiting_card_escalation' ORDER BY version DESC LIMIT 1").fetchone()
        return json.dumps({'watch_clock':{'policy_key':'waiting_card_escalation','version':row[0],'minutes':row[1]}})

    def sweep(self):
        self.conn.execute('SET SESSION AUTHORIZATION spine_app')
        try:
            return pipeline.sweep_coverage(self.conn,tenant_id=TENANT)
        finally:
            self.conn.execute('RESET SESSION AUTHORIZATION')

    def pinned_card(self, release):
        card=str(self.conn.execute("INSERT INTO spine.cards (tenant_id,base,protect) VALUES (%s,'active','impact_assessing') RETURNING card_id",(TENANT,)).fetchone()[0])
        self.conn.execute("INSERT INTO spine.impact_snapshots (tenant_id,card_id,criteria_version,graph_release_ref,memberships_digest,threshold_versions,recipient_count) VALUES (%s,%s,'fixture',%s,'x','{}',0)",(TENANT,card,release))
        return card

    def revoke(self, side):
        self.conn.execute("INSERT INTO spine.graph_authority_revocations (tenant_id,authority_id,reason) SELECT tenant_id,authority_id,'isolated withdrawal' FROM spine.graph_authorities WHERE tenant_id=%s AND operator_id=%s ON CONFLICT DO NOTHING",(TENANT,self.operators[side]))

    def test_lock_column_grants_permit_locks_but_forbid_all_actual_mutation(self):
        card=self.pinned_card('meridian-ridge-graph/v0')
        for table,column in (('cards','card_id'),('graph_coverage_tasks','task_id')):
            columns=self.conn.execute("SELECT attname FROM pg_attribute WHERE attrelid=%s::regclass AND attnum>0 AND NOT attisdropped AND has_column_privilege('spine_graph_publisher',attrelid,attnum,'UPDATE')",('spine.'+table,)).fetchall()
            self.assertEqual(columns,[(column,)])
            self.assertFalse(self.conn.execute("SELECT has_table_privilege('spine_graph_publisher',%s,'UPDATE')",('spine.'+table,)).fetchone()[0])
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_graph_publisher')
            self.conn.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR NO KEY UPDATE',(TENANT,card)).fetchone()
        with self.assertRaisesRegex(psycopg.Error,'graph_publisher_card_update_forbidden'),self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_graph_publisher')
            self.conn.execute('UPDATE spine.cards SET card_id=card_id WHERE tenant_id=%s AND card_id=%s',(TENANT,card))
        for column in ('base','tenant_id','created_at'):
            with self.subTest(column=column),self.assertRaisesRegex(psycopg.Error,'permission denied'),self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_graph_publisher')
                self.conn.execute(sql.SQL('UPDATE spine.cards SET {}={} WHERE tenant_id=%s AND card_id=%s').format(sql.Identifier(column),sql.Identifier(column)),(TENANT,card))
        first=self.prepare();self.ratify(first);self.publish(first,self.permit(first))
        task=self.as_seat('owner',pipeline.coverage_tasks)[0]
        with self.assertRaises(psycopg.Error),self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_graph_publisher')
            self.conn.execute('UPDATE spine.graph_coverage_tasks SET task_id=task_id WHERE tenant_id=%s AND task_id=%s',(TENANT,task['task_id']))
        self.as_seat('owner',pipeline.disposition,task_id=task['task_id'],reason='Task-only seat reviewed the exact duty.')
        self.assertEqual(self.as_seat('owner',pipeline.coverage_tasks),[])

    def test_wrong_but_existing_document_endpoints_refuse_the_exact_candidate(self):
        cases=[(1,1,'unit_id','policy-access'),(0,1,'building_id','unit-access'),
               (0,2,'space_id','policy-access'),(4,0,'from_space','policy-access'),
               (4,0,'to_space','unit-access'),(3,0,'asset_id','space-lobby')]
        for document,section,field,wrong in cases:
            with self.subTest(field=field):
                docs=documents();docs[document]['sections'][section]['rows'][0][field]=wrong
                candidate=self.prepare(docs)
                self.assertTrue(any(e.startswith('invalid_document_relation_types:') for e in candidate['diagnostics']))
                self.assertTrue(candidate['source_documents'])
                with self.assertRaisesRegex(pipeline.Refused,'section_ratification_not_authorized'),self.conn.transaction():
                    self.ratify(candidate)
                before=self.conn.execute('SELECT count(*) FROM spine.graph_publications WHERE tenant_id=%s',(TENANT,)).fetchone()[0]
                with self.assertRaisesRegex(pipeline.Refused,'release_validation_failed'),self.conn.transaction():
                    self.publish(candidate,self.permit(candidate))
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_publications WHERE tenant_id=%s',(TENANT,)).fetchone()[0],before)
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_ratifications WHERE tenant_id=%s AND candidate_id=%s',(TENANT,candidate['candidate_id'])).fetchone()[0],0)

    def test_lawful_64_character_node_id_publishes_with_its_exact_endpoint(self):
        node_id = 'b' * 64
        docs = documents()
        docs[0]['sections'][0]['rows'][0]['id'] = node_id
        docs[0]['sections'][1]['rows'][0]['building_id'] = node_id
        candidate = self.prepare(docs)
        self.assertEqual(candidate['diagnostics'], [])
        self.ratify(candidate)
        published = self.publish(candidate, self.permit(candidate))
        self.assertEqual(self.conn.execute(
            "SELECT node_id,node_type,label FROM spine.graph_nodes "
            "WHERE tenant_id=%s AND release_id=%s AND node_id=%s",
            (TENANT, published['release_id'], node_id)).fetchall(),
            [(node_id, 'building', 'Aspen Hall')])
        self.assertEqual(self.conn.execute(
            "SELECT dst_node FROM spine.graph_edges WHERE tenant_id=%s "
            "AND release_id=%s AND src_node='space-lobby' AND edge_type='part_of'",
            (TENANT, published['release_id'])).fetchall(), [(node_id,)])

    def test_stored_node_name_laws_are_diagnostics_and_refuse_without_partial_publication(self):
        cases = (('b' * 65, 'graph_nodes_node_id_is_a_name'),
                 ('bldg-555-0142', 'graph_nodes_node_id_is_not_a_way_to_reach_a_person'))
        tables = ('releases', 'graph_releases', 'graph_nodes', 'graph_edges',
                  'graph_publications', 'graph_ratification_heads',
                  'graph_coverage_tasks', 'graph_task_preflights', 'graph_ratifications')
        for node_id, constraint in cases:
            with self.subTest(node_id=node_id):
                # Keep the endpoint lawful: the sole defect is the node name.
                docs = documents()
                docs[0]['sections'][0]['rows'][0]['id'] = node_id
                docs[0]['sections'][1]['rows'][0]['building_id'] = node_id
                candidate = self.prepare(docs)
                self.assertEqual(candidate['diagnostics'], ['invalid_document_identifier'])
                self.assertIn(node_id, [node['id'] for node in candidate['nodes']])
                sources = {source['body']['key']: source['body']
                           for source in candidate['source_documents']}
                self.assertEqual(sources['facilities'], docs[0])
                reread = self.as_seat('campus', pipeline.read_candidate,
                                     candidate_id=candidate['candidate_id'])
                self.assertEqual(reread['diagnostics'], candidate['diagnostics'])
                # The actual stored guard must also bite, under a valid ontology
                # and seeded release, with no disabled trigger or bypass role.
                with self.assertRaises(psycopg.errors.CheckViolation) as rejected, self.conn.transaction():
                    self.conn.execute(
                        "INSERT INTO spine.graph_nodes (tenant_id,release_id,ontology_release,"
                        "node_id,node_type,label,epistemic_class,provenance) VALUES "
                        "(%s,'meridian-ridge-graph/v0',%s,%s,'building',"
                        "'Fictional boundary building','asserted_fact','{}')",
                        (TENANT, ONTOLOGY, node_id))
                self.assertEqual(rejected.exception.diag.constraint_name, constraint)
                self.assertEqual(self.conn.execute('SELECT 1').fetchone(), (1,))
                with self.assertRaisesRegex(pipeline.Refused, 'section_ratification_not_authorized'), self.conn.transaction():
                    self.ratify(candidate)
                self.assertEqual(self.conn.execute(
                    'SELECT count(*) FROM spine.graph_ratifications WHERE tenant_id=%s AND candidate_id=%s',
                    (TENANT, candidate['candidate_id'])).fetchone()[0], 0)
                permit = self.permit(candidate)
                before = {table: self.conn.execute('SELECT count(*) FROM spine.' + table).fetchone()[0]
                          for table in tables}
                with self.assertRaisesRegex(pipeline.Refused, 'release_validation_failed'), self.conn.transaction():
                    self.publish(candidate, permit)
                self.assertEqual(before, {table: self.conn.execute('SELECT count(*) FROM spine.' + table).fetchone()[0]
                                          for table in tables})
                self.assertEqual(self.as_seat('campus', pipeline.read_candidate,
                    candidate_id=candidate['candidate_id'])['diagnostics'], ['invalid_document_identifier'])

    def test_invalid_node_name_diagnostic_keeps_missing_endpoint_visible_and_transaction_usable(self):
        docs = documents()
        docs[0]['sections'][0]['rows'][0]['id'] = 'b' * 65
        # Deliberately leave the original building reference, so both defects
        # remain visible; an invalid name must not skip the endpoint checks.
        candidate = self.prepare(docs)
        self.assertIn('invalid_document_identifier', candidate['diagnostics'])
        self.assertIn('missing_endpoint:space-lobby:bldg-aspen', candidate['diagnostics'])
        self.assertTrue(candidate['source_documents'])
        self.assertEqual(self.conn.execute('SELECT 1').fetchone(), (1,))

    def test_task_only_actors_work_without_ratification_and_withdrawal_preserves_clock(self):
        card=self.pinned_card('meridian-ridge-graph/v0')
        candidate=self.prepare();self.ratify(candidate);self.publish(candidate,self.permit(candidate))
        task=self.as_seat('owner',pipeline.coverage_tasks)[0]
        self.assertNotIn(self.operators['owner'],(self.operators['campus'],self.operators['libration']))
        self.assertEqual(self.as_seat('owner',pipeline.task_context,task_id=task['task_id'])['task']['card_id'],card)
        section=candidate['sections'][0]
        denied_calls=[(pipeline.read_candidate,{'candidate_id':candidate['candidate_id']},'read_candidate(uuid,uuid,uuid)'),
            (pipeline.ratify,{'candidate_id':candidate['candidate_id'],'candidate_digest':candidate['digest'],'section':section['id'],'section_digest':section['digest'],'reason':'No review purpose'},'ratify(uuid,uuid,uuid,text,text,text,text)'),
            (pipeline.publish,{'candidate_id':candidate['candidate_id'],'candidate_digest':candidate['digest'],'permit_id':str(uuid.uuid4()),'coverage_policy_id':str(uuid.uuid4()),'owner_receipt':str(uuid.uuid4()),'next_receipt':str(uuid.uuid4())},'publish(uuid,uuid,uuid,text,uuid,uuid,uuid,uuid)')]
        for function,kwargs,signature in denied_calls:
            with self.subTest(signature=signature):
                with self.assertRaisesRegex(pipeline.Refused,'graph_operation_refused') as failure,self.conn.transaction():self.as_seat('owner',function,**kwargs)
                self.assertEqual(failure.exception.__cause__.sqlstate,'42501')
                self.assertIn('permission denied for function',failure.exception.__cause__.diag.message_primary)
                with self.conn.transaction(force_rollback=True):
                    self.conn.execute(sql.SQL('GRANT EXECUTE ON FUNCTION graph_build.'+signature+' TO fixture_graph_owner'))
                    with self.assertRaisesRegex(pipeline.Refused,'graph_seat_not_authorized'),self.conn.transaction():self.as_seat('owner',function,**kwargs)
                self.assertFalse(self.conn.execute("SELECT has_function_privilege('fixture_graph_owner',%s,'EXECUTE')",('graph_build.'+signature,)).fetchone()[0])
        stranger=provision_task(self.conn,'stranger');self.operators['stranger']=stranger
        self.assertEqual(self.as_seat('stranger',pipeline.coverage_tasks),[])
        with self.assertRaisesRegex(pipeline.Refused,'task_owner_required'),self.conn.transaction():
            self.as_seat('stranger',pipeline.disposition,task_id=task['task_id'],reason='Wrong seat')
        self.revoke('owner');self.sweep()
        next_task=self.as_seat('next',pipeline.coverage_tasks)[0]
        self.assertTrue(next_task['escalated']);self.assertEqual(next_task['deadline'],task['deadline'])
        with self.assertRaisesRegex(pipeline.Refused,'graph_task_seat_not_authorized'),self.conn.transaction():self.as_seat('owner',pipeline.coverage_tasks)
        self.as_seat('next',pipeline.disposition,task_id=task['task_id'],reason='Named next actor completed the retained duty.')

    def test_both_owner_withdrawal_repairs_existing_duty_without_clock_or_history_loss(self):
        self.pinned_card('meridian-ridge-graph/v0')
        candidate=self.prepare();self.ratify(candidate);self.publish(candidate,self.permit(candidate))
        old=self.as_seat('owner',pipeline.coverage_tasks)[0]
        self.revoke('owner');self.revoke('next');self.sweep()
        blocked=self.as_seat('campus',pipeline.coverage_oversight)[0]
        self.assertEqual(blocked['state'],'requires_policy_repair');self.assertFalse(blocked['can_dispose'])
        for side in ('successor','successor_next'):self.operators[side]=provision_task(self.conn,side)
        self.conn.execute('INSERT INTO spine.graph_coverage_policies (tenant_id,version,owner_operator,next_operator,repair_existing) VALUES (%s,2,%s,%s,true)',(TENANT,self.operators['successor'],self.operators['successor_next']))
        self.sweep();self.sweep()
        new=self.as_seat('successor',pipeline.coverage_tasks)[0]
        self.assertEqual(new['supersedes_task_id'],old['task_id'])
        for field in ('deadline','episode_at','changes','old_release','new_release'):self.assertEqual(new[field],old[field])
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.graph_task_actions WHERE tenant_id=%s AND task_id=%s AND action='transferred'",(TENANT,old['task_id'])).fetchone()[0],1)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_coverage_tasks WHERE tenant_id=%s AND supersedes_task_id=%s',(TENANT,old['task_id'])).fetchone()[0],1)
        self.as_seat('successor_next',pipeline.disposition,task_id=new['task_id'],reason='Successor reviewed the retained original cause.')
        self.assertEqual(self.as_seat('successor',pipeline.coverage_tasks),[])

    def test_unavailable_task_mapping_refuses_release_atomically(self):
        candidate=self.prepare();self.ratify(candidate);permit=self.permit(candidate);self.revoke('owner')
        with self.assertRaisesRegex(pipeline.Refused,'coverage_owner_chain_unavailable'),self.conn.transaction():self.publish(candidate,permit)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_publications WHERE tenant_id=%s',(TENANT,)).fetchone()[0],0)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_coverage_tasks WHERE tenant_id=%s',(TENANT,)).fetchone()[0],0)

    def test_later_source_expiry_creates_a_distinct_owned_episode_after_review(self):
        times=self.conn.execute("SELECT clock_timestamp()+interval '30 seconds',clock_timestamp()+interval '35 seconds'").fetchone()
        docs=documents();docs[3]['valid_until']=times[0].isoformat();docs[4]['valid_until']=times[1].isoformat()
        candidate=self.prepare(docs);self.ratify(candidate);release=self.publish(candidate,self.permit(candidate))['release_id']
        card=self.pinned_card(release)
        def expire(at):
            self.conn.execute("SELECT pg_sleep(greatest(0,extract(epoch FROM %s::timestamptz-clock_timestamp())+.02))",(at,));self.sweep()
        expire(times[0]);first=self.as_seat('owner',pipeline.coverage_tasks)[0]
        self.assertEqual(first['kind'],'expired_source');self.assertTrue(first['changes']['source_refs'])
        self.assertEqual({x['source_document'] for x in first['changes']['source_refs']},{'shops'})
        self.as_seat('owner',pipeline.disposition,task_id=first['task_id'],reason='Reviewed only the first source-expiry episode.')
        expire(times[1]);second=self.as_seat('owner',pipeline.coverage_tasks)[0]
        self.assertNotEqual(second['task_id'],first['task_id']);self.assertNotEqual(second['episode_at'],first['episode_at'])
        self.assertEqual({x['source_document'] for x in second['changes']['source_refs']},{'access-plan'})
        self.assertGreater(second['deadline'],first['deadline']);self.sweep()
        self.assertEqual(self.as_seat('owner',pipeline.coverage_tasks)[0]['deadline'],second['deadline'])
        self.assertEqual(pipeline.pinned_release(self.conn.cursor(),tenant_id=TENANT,card_id=card,require_pin=True)[0],release)

    def test_source_expiry_revision_has_separate_evidence_delta_from_structural_diff(self):
        first=self.prepare();self.ratify(first);self.publish(first,self.permit(first))
        docs=documents('2');docs[0]['valid_until']='2031-01-01T00:00:00Z'
        second=self.prepare(docs)
        self.assertEqual(second['diff']['nodes'],[]);self.assertEqual(second['diff']['edges'],[])
        self.assertNotEqual(second['diff']['evidence']['before'],second['diff']['evidence']['after'])

    def test_repair_linkages_refuse_a_foreign_tenant_task(self):
        self.pinned_card('meridian-ridge-graph/v0')
        candidate=self.prepare();self.ratify(candidate);self.publish(candidate,self.permit(candidate))
        local=self.as_seat('owner',pipeline.coverage_tasks)[0]
        foreign=str(uuid.uuid4())
        self.conn.execute("INSERT INTO spine.tenants (tenant_id,slug,display_name,synthetic) VALUES (%s,'graph-link-fixture','Fictional linkage tenant',true)",(foreign,))
        foreign_ops=[]
        for index in (1,2):
            foreign_ops.append(self.conn.execute("INSERT INTO spine.operators (tenant_id,handle,display_name,password_hash) SELECT %s,%s,'Fictional foreign task seat',password_hash FROM spine.operators WHERE tenant_id=%s LIMIT 1 RETURNING operator_id",(foreign,'link-seat-'+str(index),TENANT)).fetchone()[0])
        foreign_card=self.conn.execute("INSERT INTO spine.cards (tenant_id,base) VALUES (%s,'active') RETURNING card_id",(foreign,)).fetchone()[0]
        self.conn.execute("INSERT INTO spine.graph_releases (tenant_id,release_id,ontology_release,compiled_from) VALUES (%s,'meridian-ridge-graph/v0',%s,'{}')",(foreign,ONTOLOGY))
        policy=self.conn.execute('INSERT INTO spine.graph_coverage_policies (tenant_id,owner_operator,next_operator) VALUES (%s,%s,%s) RETURNING policy_id',(foreign,*foreign_ops)).fetchone()[0]
        foreign_task=self.conn.execute("INSERT INTO spine.graph_coverage_tasks (tenant_id,card_id,episode_at,old_release,new_release,owner_operator,next_operator,deadline,policy_id,changes) VALUES (%s,%s,now(),'meridian-ridge-graph/v0','meridian-ridge-graph/v0',%s,%s,now(),%s,'{}') RETURNING task_id",(foreign,foreign_card,*foreign_ops,policy)).fetchone()[0]
        for statement,args in (
            ("INSERT INTO spine.graph_coverage_tasks (tenant_id,card_id,episode_at,supersedes_task_id,old_release,new_release,owner_operator,next_operator,deadline,policy_id,changes) SELECT tenant_id,card_id,episode_at+interval '1 second',%s,old_release,new_release,owner_operator,next_operator,deadline,policy_id,changes FROM spine.graph_coverage_tasks WHERE tenant_id=%s AND task_id=%s",(foreign_task,TENANT,local['task_id'])),
            ("INSERT INTO spine.graph_task_actions (tenant_id,task_id,action,operator_id,reason,successor_task_id) VALUES (%s,%s,'transferred',%s,'Foreign successor denied',%s)",(TENANT,local['task_id'],self.operators['owner'],foreign_task))):
            with self.assertRaises(psycopg.Error),self.conn.transaction():self.conn.execute(statement,args)

    def test_database_receipts_are_exact_immutable_short_lived_and_replay_writes_nothing(self):
        card=self.pinned_card('meridian-ridge-graph/v0')
        candidate=self.prepare();self.ratify(candidate);permit=self.permit(candidate)
        bound=self.publication_args(candidate,permit)
        receipt=self.conn.execute('SELECT authority_id,principal,principal_oid,created_at,valid_until FROM spine.graph_task_preflights WHERE tenant_id=%s AND receipt_id=%s',(TENANT,bound['owner_receipt'])).fetchone()
        self.assertEqual(receipt[1],'fixture_graph_owner');self.assertGreater(receipt[4],receipt[3]);self.assertLessEqual((receipt[4]-receipt[3]).total_seconds(),60.1)
        self.assertIsNone(self.conn.execute("SELECT to_regprocedure('graph_build.publish(uuid,uuid,uuid,text,uuid)')").fetchone()[0])
        for changes in ({'owner_receipt':str(uuid.uuid4())},{'owner_receipt':bound['next_receipt'],'next_receipt':bound['owner_receipt']},{'coverage_policy_id':str(uuid.uuid4())}):
            expected='coverage_policy_changed' if 'coverage_policy_id' in changes else 'stale_task_preflight'
            with self.subTest(changes=changes),self.assertRaisesRegex(pipeline.Refused,expected),self.conn.transaction():
                self.as_seat('campus',pipeline.publish,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,**(bound|changes))
        for corruption in ('expired','principal_oid'):
            # Explicit administrative corruption fixture; never called a
            # successful task-principal preflight.
            copied=str(uuid.uuid4())
            self.conn.execute("INSERT INTO spine.graph_task_preflights(tenant_id,receipt_id,policy_id,candidate_id,candidate_digest,permit_id,authority_id,principal,principal_oid,valid_until) SELECT tenant_id,%s,policy_id,candidate_id,candidate_digest,permit_id,authority_id,principal,CASE WHEN %s='principal_oid' THEN 0::oid ELSE principal_oid END,CASE WHEN %s='expired' THEN clock_timestamp()-interval '1 second' ELSE valid_until END FROM spine.graph_task_preflights WHERE tenant_id=%s AND receipt_id=%s",(copied,corruption,corruption,TENANT,bound['owner_receipt']))
            with self.assertRaisesRegex(pipeline.Refused,'stale_task_preflight'),self.conn.transaction():
                self.as_seat('campus',pipeline.publish,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,**(bound|{'owner_receipt':copied}))
        other_candidate=self.prepare(documents('other-receipt','Other candidate'))
        other_bound=self.publication_args(other_candidate,self.permit(other_candidate))
        with self.assertRaisesRegex(pipeline.Refused,'stale_task_preflight'),self.conn.transaction():
            self.as_seat('campus',pipeline.publish,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,**other_bound)
        other_permit=self.permit(candidate)
        with self.assertRaisesRegex(pipeline.Refused,'stale_task_preflight'),self.conn.transaction():
            self.as_seat('campus',pipeline.publish,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=other_permit,**bound)
        result=self.as_seat('campus',pipeline.publish,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,**bound)
        self.revoke('owner');self.revoke('next')
        before=[self.conn.execute('SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s',(TENANT,)).fetchone()[0] for table in ('graph_task_preflights','graph_publications','graph_coverage_tasks','graph_task_actions')]
        self.assertEqual(self.publish(candidate,permit),result)
        after=[self.conn.execute('SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s',(TENANT,)).fetchone()[0] for table in ('graph_task_preflights','graph_publications','graph_coverage_tasks','graph_task_actions')]
        self.assertEqual(before,after)
        self.assertEqual(pipeline.pinned_release(self.conn.cursor(),tenant_id=TENANT,card_id=card,require_pin=True)[0],'meridian-ridge-graph/v0')
        with self.assertRaises(psycopg.Error),self.conn.transaction():self.conn.execute('UPDATE spine.graph_task_preflights SET principal=principal')

    def test_expiry_under_withdrawn_policy_preserves_existing_escalation_and_original_clock(self):
        times=self.conn.execute("SELECT clock_timestamp()+interval '30 seconds'").fetchone()[0]
        docs=documents();docs[3]['valid_until']=times.isoformat()
        candidate=self.prepare(docs);self.ratify(candidate);release=self.publish(candidate,self.permit(candidate))['release_id']
        card=self.pinned_card(release)
        revised=self.prepare(documents('2','Newer fictional release'));self.ratify(revised);self.publish(revised,self.permit(revised))
        original=self.as_seat('owner',pipeline.coverage_tasks)[0]
        self.revoke('owner');self.revoke('next')
        self.conn.execute("SELECT pg_sleep(greatest(0,extract(epoch FROM %s::timestamptz-clock_timestamp())+.02))",(times,))
        outcome=self.sweep();self.assertEqual(outcome['state'],'complete');self.assertGreaterEqual(outcome['escalated'],2)
        blocked=self.as_seat('campus',pipeline.coverage_oversight)
        self.assertEqual({t['kind'] for t in blocked},{'proposed_new_coverage','expired_source'})
        self.assertTrue(all(t['state']=='requires_policy_repair' for t in blocked))
        self.assertEqual(next(t for t in blocked if t['task_id']==original['task_id'])['deadline'],original['deadline'])
        for side in ('successor','successor_next'):self.operators[side]=provision_task(self.conn,side)
        self.conn.execute('INSERT INTO spine.graph_coverage_policies (tenant_id,version,owner_operator,next_operator,repair_existing) VALUES (%s,2,%s,%s,true)',(TENANT,self.operators['successor'],self.operators['successor_next']))
        self.sweep();self.sweep();repaired=self.as_seat('successor',pipeline.coverage_tasks)
        self.assertEqual(len(repaired),2)
        for task in repaired:
            old=next(t for t in blocked if t['task_id']==task['supersedes_task_id'])
            self.assertEqual(task['deadline'],old['deadline']);self.assertEqual(task['changes'],old['changes'])
        self.assertEqual(pipeline.pinned_release(self.conn.cursor(),tenant_id=TENANT,card_id=card,require_pin=True)[0],release)

    def test_missing_legacy_watch_is_visible_unconsumed_and_cannot_rollback_existing_escalation(self):
        self.pinned_card('meridian-ridge-graph/v0')
        candidate=self.prepare();self.ratify(candidate);self.publish(candidate,self.permit(candidate))
        task=self.as_seat('owner',pipeline.coverage_tasks)[0]
        release='fixture-unsupported-watch/v1'
        self.conn.execute("INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at) VALUES(%s,'graph','isolated unsupported-watch fixture',current_date)",(release,))
        self.conn.execute("INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) VALUES(%s,%s,%s,'{}')",(TENANT,release,ONTOLOGY))
        self.conn.execute("INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance,method_model,confidence,expiry) VALUES(%s,%s,%s,'unwatched','building','Unwatched fictional source','asserted_fact','{}','typed-document/v1',1,clock_timestamp()-interval '1 hour')",(TENANT,release,ONTOLOGY))
        self.pinned_card(release);self.revoke('owner')
        first=self.sweep();second=self.sweep()
        self.assertEqual(first['state'],'discovery_refused');self.assertEqual(first['deferred_episodes'],second['deferred_episodes'])
        self.assertEqual(first['deferred_episodes'][0]['reason'],'missing_legacy_watch_reference')
        after=self.as_seat('next',pipeline.coverage_tasks)[0]
        self.assertTrue(after['escalated']);self.assertEqual(after['deadline'],task['deadline'])
        self.assertEqual(self.as_seat('campus',pipeline.coverage_deferrals)[0]['reason'],'missing_legacy_watch_reference')
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.graph_coverage_tasks WHERE tenant_id=%s AND new_release=%s",(TENANT,release)).fetchone()[0],0)

    def test_missing_policy_and_unknown_clock_remain_unconsumed_expiry_facts(self):
        for mode in ('coverage_policy_missing','source_watch_clock_unavailable'):
            with self.subTest(mode=mode):
                tenant=str(uuid.uuid4())
                self.conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,'Fictional deferred expiry tenant',true)",(tenant,'expiry-'+tenant))
                watch=json.loads(self.fixture_watch())
                if mode=='source_watch_clock_unavailable':
                    watch['watch_clock']['version']=2147483647
                    ops=[]
                    for index in (1,2):ops.append(self.conn.execute("INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash) SELECT %s,%s,'Fictional unavailable seat',password_hash FROM spine.operators WHERE tenant_id=%s LIMIT 1 RETURNING operator_id",(tenant,'clock-seat-'+str(index),TENANT)).fetchone()[0])
                    self.conn.execute('INSERT INTO spine.graph_coverage_policies(tenant_id,owner_operator,next_operator) VALUES(%s,%s,%s)',(tenant,*ops))
                self.conn.execute("INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) VALUES(%s,'meridian-ridge-graph/v0',%s,%s)",(tenant,ONTOLOGY,json.dumps(watch)))
                self.conn.execute("INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance,method_model,confidence,expiry) VALUES(%s,'meridian-ridge-graph/v0',%s,'deferred-source','building','Deferred fictional source','asserted_fact','{}','typed-document/v1',1,clock_timestamp()-interval '1 hour')",(tenant,ONTOLOGY))
                card=self.conn.execute("INSERT INTO spine.cards(tenant_id,base) VALUES(%s,'active') RETURNING card_id",(tenant,)).fetchone()[0]
                self.conn.execute("INSERT INTO spine.impact_snapshots(tenant_id,card_id,criteria_version,graph_release_ref,memberships_digest,threshold_versions,recipient_count) VALUES(%s,%s,'fixture','meridian-ridge-graph/v0','x','{}',0)",(tenant,card))
                self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,));self.conn.execute('SET SESSION AUTHORIZATION spine_app')
                try:
                    first=pipeline.sweep_coverage(self.conn,tenant_id=tenant);second=pipeline.sweep_coverage(self.conn,tenant_id=tenant)
                    self.assertEqual(first['state'],'discovery_refused');self.assertEqual(first['deferred_episodes'],second['deferred_episodes'])
                    self.assertEqual(first['deferred_episodes'][0]['reason'],mode)
                finally:
                    self.conn.execute('RESET SESSION AUTHORIZATION');self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(TENANT,))
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_coverage_tasks WHERE tenant_id=%s',(tenant,)).fetchone()[0],0)

    def live_counts(self):
        return (self.conn.execute("SELECT count(*) FROM spine.releases WHERE kind='graph'").fetchone()[0],
                self.conn.execute('SELECT count(*) FROM spine.graph_releases WHERE tenant_id=%s',(TENANT,)).fetchone()[0],
                self.conn.execute('SELECT coalesce(max(ordinal),0) FROM spine.graph_ratification_heads WHERE tenant_id=%s',(TENANT,)).fetchone()[0],
                self.conn.execute('SELECT count(*) FROM spine.graph_coverage_tasks WHERE tenant_id=%s',(TENANT,)).fetchone()[0])

    def fixture_permission(self, action, kind, name, principal):
        direction='TO' if action=='GRANT' else 'FROM'
        if kind=='schema':statement=sql.SQL(action+' USAGE ON SCHEMA '+name+' '+direction+' {}')
        else:statement=sql.SQL(action+' EXECUTE ON FUNCTION '+name+' '+direction+' {}')
        self.conn.execute(statement.format(sql.Identifier(principal)))

    def remove_one_fixture_capability(self,kind,name):
        # Preserve every other role's ORIGINAL effective permission before
        # withdrawing PUBLIC's fixture grant (needed for current_tenant).
        # The entire case is rolled back, not applied to deployed principals.
        principal='fixture_graph_owner'
        predicate='has_schema_privilege' if kind=='schema' else 'has_function_privilege'
        privilege='USAGE' if kind=='schema' else 'EXECUTE'
        others=self.conn.execute('SELECT rolname FROM pg_roles WHERE rolname<>%s AND '+predicate+'(oid,%s,%s)',(principal,name,privilege)).fetchall()
        for role, in others:self.fixture_permission('GRANT',kind,name,role)
        direction='USAGE ON SCHEMA ' if kind=='schema' else 'EXECUTE ON FUNCTION '
        self.conn.execute('REVOKE '+direction+name+' FROM PUBLIC')
        self.fixture_permission('REVOKE',kind,name,principal)
        self.assertFalse(self.conn.execute('SELECT '+predicate+'(%s::name,%s,%s)',(principal,name,privilege)).fetchone()[0])

    def test_each_required_capability_is_refused_before_and_after_authentic_preflight(self):
        requirements=[('schema','spine'),('schema','graph_build'),('function','spine.current_tenant()'),
            ('function','graph_build.task_preflight(uuid,uuid,uuid,uuid,text,uuid)'),
            ('function','graph_build.coverage_tasks(uuid,uuid)'),('function','graph_build.task_context(uuid,uuid,uuid)'),
            ('function','graph_build.disposition(uuid,uuid,uuid,text)')]
        for index,(kind,name) in enumerate(requirements):
            with self.subTest(permission=name),self.conn.transaction(force_rollback=True):
                self.pinned_card('meridian-ridge-graph/v0')
                candidate=self.prepare(documents('cap-'+str(index)));self.ratify(candidate);permit=self.permit(candidate)
                bound=self.publication_args(candidate,permit)
                before=self.live_counts()
                receipts=self.conn.execute('SELECT count(*) FROM spine.graph_task_preflights WHERE tenant_id=%s',(TENANT,)).fetchone()[0]
                self.remove_one_fixture_capability(kind,name)
                self.assertFalse(self.conn.execute("SELECT graph_build.task_ready(%s,%s)",(TENANT,self.operators['owner'])).fetchone()[0])
                with self.assertRaisesRegex(pipeline.Refused,'coverage_owner_chain_unavailable'),self.conn.transaction():
                    self.as_seat('campus',pipeline.coverage_readiness,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit)
                with self.assertRaises(pipeline.Refused),self.conn.transaction():
                    self.as_seat('owner',pipeline.task_preflight,coverage_policy_id=bound['coverage_policy_id'],candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit)
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_task_preflights WHERE tenant_id=%s',(TENANT,)).fetchone()[0],receipts)
                # A separate valid principal/grant for the SAME operator does
                # not rescue the authentic receipt's exact incapable role.
                alternative=provision_task(self.conn,'alternative')
                self.conn.execute("INSERT INTO spine.graph_authorities(tenant_id,operator_id,principal,purpose,side,sections,authority_ref,valid_until) VALUES(%s,%s,'fixture_graph_alternative','owned_task',NULL,'[]','isolated alternate mapping',clock_timestamp()+interval '1 day')",(TENANT,self.operators['owner']))
                self.assertTrue(self.conn.execute('SELECT graph_build.task_ready(%s,%s)',(TENANT,self.operators['owner'])).fetchone()[0])
                with self.assertRaisesRegex(pipeline.Refused,'stale_task_preflight'),self.conn.transaction():
                    self.as_seat('campus',pipeline.publish,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,**bound)
                self.assertEqual(self.live_counts(),before)
                self.conn.execute("INSERT INTO spine.graph_authority_revocations(tenant_id,authority_id,reason) SELECT tenant_id,authority_id,'isolated alternative withdrawn after exact-binding negative' FROM spine.graph_authorities WHERE tenant_id=%s AND principal='fixture_graph_alternative'",(TENANT,))
                self.fixture_permission('GRANT',kind,name,'fixture_graph_owner')
                released=self.publish(candidate,permit)
                task=self.as_seat('owner',pipeline.coverage_tasks)[0]
                self.assertTrue(self.as_seat('owner',pipeline.task_context,task_id=task['task_id']))
                self.fixture_permission('REVOKE',kind,name,'fixture_graph_owner')
                self.sweep()
                unavailable=self.as_seat('next',pipeline.coverage_tasks)[0]
                self.assertFalse(unavailable['owner_available']);self.assertTrue(unavailable['escalated'])
                self.assertEqual(unavailable['deadline'],task['deadline'])
                self.fixture_permission('GRANT',kind,name,'fixture_graph_owner')
                self.as_seat('owner',pipeline.disposition,task_id=task['task_id'],reason='Restored only this isolated capability; exact duty reviewed.')
                self.assertEqual(self.as_seat('next',pipeline.coverage_tasks),[])
                self.assertTrue(released['release_id'])

    def test_actual_role_recreation_invalidates_the_old_receipt_oid(self):
        self.pinned_card('meridian-ridge-graph/v0')
        candidate=self.prepare();self.ratify(candidate);permit=self.permit(candidate);bound=self.publication_args(candidate,permit)
        old=self.conn.execute("SELECT oid FROM pg_roles WHERE rolname='fixture_graph_owner'").fetchone()[0]
        before=self.live_counts()
        self.conn.execute('DROP OWNED BY fixture_graph_owner');self.conn.execute('DROP ROLE fixture_graph_owner')
        self.conn.execute('CREATE ROLE fixture_graph_owner NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEROLE NOCREATEDB')
        self.conn.execute('GRANT USAGE ON SCHEMA spine,graph_build TO fixture_graph_owner')
        self.conn.execute('GRANT EXECUTE ON FUNCTION spine.current_tenant() TO fixture_graph_owner')
        for name in ('task_preflight(uuid,uuid,uuid,uuid,text,uuid)','coverage_tasks(uuid,uuid)','task_context(uuid,uuid,uuid)','disposition(uuid,uuid,uuid,text)'):
            self.conn.execute('GRANT EXECUTE ON FUNCTION graph_build.'+name+' TO fixture_graph_owner')
        new=self.conn.execute("SELECT oid FROM pg_roles WHERE rolname='fixture_graph_owner'").fetchone()[0]
        self.assertNotEqual(old,new)
        self.assertEqual(self.conn.execute('SELECT principal_oid FROM spine.graph_task_preflights WHERE tenant_id=%s AND receipt_id=%s',(TENANT,bound['owner_receipt'])).fetchone()[0],old)
        with self.assertRaisesRegex(pipeline.Refused,'stale_task_preflight'),self.conn.transaction():
            self.as_seat('campus',pipeline.publish,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,**bound)
        self.assertEqual(self.live_counts(),before)
        fresh=self.publication_args(candidate,permit)
        self.assertEqual(self.conn.execute('SELECT principal_oid FROM spine.graph_task_preflights WHERE tenant_id=%s AND receipt_id=%s',(TENANT,fresh['owner_receipt'])).fetchone()[0],new)
        self.as_seat('campus',pipeline.publish,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,**fresh)

    def test_authentic_receipts_expire_on_the_database_clock_with_authority_still_valid(self):
        self.pinned_card('meridian-ridge-graph/v0')
        candidate=self.prepare();self.ratify(candidate);permit=self.permit(candidate);bound=self.publication_args(candidate,permit)
        deadline=self.conn.execute('SELECT max(valid_until) FROM spine.graph_task_preflights WHERE tenant_id=%s AND receipt_id IN(%s,%s)',(TENANT,bound['owner_receipt'],bound['next_receipt'])).fetchone()[0]
        before=self.live_counts()
        self.conn.execute("SELECT pg_sleep(greatest(0,extract(epoch FROM %s::timestamptz-clock_timestamp())+.02))",(deadline,))
        self.assertTrue(self.conn.execute('SELECT clock_timestamp()>%s',(deadline,)).fetchone()[0])
        self.assertTrue(self.conn.execute('SELECT graph_build.task_ready(%s,%s)',(TENANT,self.operators['owner'])).fetchone()[0])
        with self.assertRaisesRegex(pipeline.Refused,'stale_task_preflight'),self.conn.transaction():
            self.as_seat('campus',pipeline.publish,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,**bound)
        self.assertEqual(self.live_counts(),before)
        self.publish(candidate,permit)

    def test_authentic_other_tenant_receipts_cannot_bind_this_tenant_release(self):
        self.pinned_card('meridian-ridge-graph/v0')
        candidate=self.prepare();self.ratify(candidate);permit=self.permit(candidate);before=self.live_counts()
        foreign=str(uuid.uuid4())
        self.conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,'Fictional receipt tenant',true)",(foreign,'receipt-'+foreign))
        ops={}
        for side in ('campus','owner','next'):
            ops[side]=str(self.conn.execute("INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash) SELECT %s,%s,'Fictional scoped receipt actor',password_hash FROM spine.operators WHERE tenant_id=%s LIMIT 1 RETURNING operator_id",(foreign,'foreign-'+side,TENANT)).fetchone()[0])
            self.conn.execute("INSERT INTO spine.graph_authorities(tenant_id,operator_id,principal,purpose,side,sections,authority_ref,valid_until) VALUES(%s,%s,%s,%s,%s,%s,'isolated other-tenant mapping',clock_timestamp()+interval '1 day')",(foreign,ops[side],'fixture_graph_'+side,'section_review' if side=='campus' else 'owned_task','campus' if side=='campus' else None,'["*"]' if side=='campus' else '[]'))
        self.conn.execute('INSERT INTO spine.graph_coverage_policies(tenant_id,owner_operator,next_operator) VALUES(%s,%s,%s)',(foreign,ops['owner'],ops['next']))
        self.conn.execute("INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) VALUES(%s,'meridian-ridge-graph/v0',%s,'{}')",(foreign,ONTOLOGY))
        def foreign_call(side,fn,**kwargs):
            self.conn.execute(sql.SQL('SET SESSION AUTHORIZATION {}').format(sql.Identifier('fixture_graph_'+side)))
            try:return fn(self.conn,tenant_id=foreign,operator_id=ops[side],**kwargs)
            finally:self.conn.execute('RESET SESSION AUTHORIZATION')
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(foreign,))
        try:
            fc=foreign_call('campus',pipeline.prepare,documents=documents(),ontology_release=ONTOLOGY)
            fp=str(self.conn.execute("INSERT INTO spine.graph_publication_permits(tenant_id,candidate_id,candidate_digest,authority_ref,control_digest,valid_until) VALUES(%s,%s,%s,'isolated other-tenant permit',repeat('a',64),clock_timestamp()+interval '1 hour') RETURNING permit_id",(foreign,fc['candidate_id'],fc['digest'])).fetchone()[0])
            ready=foreign_call('campus',pipeline.coverage_readiness,candidate_id=fc['candidate_id'],candidate_digest=fc['digest'],permit_id=fp)
            receipts=[foreign_call(side,pipeline.task_preflight,coverage_policy_id=ready['policy_id'],candidate_id=fc['candidate_id'],candidate_digest=fc['digest'],permit_id=fp) for side in ('owner','next')]
        finally:self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(TENANT,))
        own_policy=self.as_seat('campus',pipeline.coverage_readiness,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit)['policy_id']
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_task_preflights WHERE tenant_id=%s AND receipt_id IN(%s,%s)',(foreign,*receipts)).fetchone()[0],2)
        with self.assertRaisesRegex(pipeline.Refused,'stale_task_preflight'),self.conn.transaction():
            self.as_seat('campus',pipeline.publish,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,coverage_policy_id=own_policy,owner_receipt=receipts[0],next_receipt=receipts[1])
        # The administrative foreign baseline is deliberately excluded from
        # the global count; this attempt itself writes no live row anywhere.
        after=self.live_counts();self.assertEqual(after[1:],before[1:]);self.assertEqual(after[0],before[0])
        self.publish(candidate,permit)

    def test_receipt_deadline_uses_the_earlier_real_authority_expiry(self):
        candidate=self.prepare();self.ratify(candidate);permit=self.permit(candidate)
        self.revoke('owner')
        expires=self.conn.execute("INSERT INTO spine.graph_authorities(tenant_id,operator_id,principal,purpose,side,sections,authority_ref,valid_until) VALUES(%s,%s,'fixture_graph_owner','owned_task',NULL,'[]','isolated short grant',clock_timestamp()+interval '20 seconds') RETURNING valid_until",(TENANT,self.operators['owner'])).fetchone()[0]
        ready=self.as_seat('campus',pipeline.coverage_readiness,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit)
        receipt=self.as_seat('owner',pipeline.task_preflight,coverage_policy_id=ready['policy_id'],candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit)
        self.assertEqual(self.conn.execute('SELECT valid_until FROM spine.graph_task_preflights WHERE tenant_id=%s AND receipt_id=%s',(TENANT,receipt)).fetchone()[0],expires)

    def test_documents_extract_page_run_provenance_and_immutable_candidates(self):
        candidate = self.prepare()
        self.assertFalse(candidate['diagnostics'])
        self.assertEqual(len(candidate['sources']), 5)
        self.assertEqual({n['type'] for n in candidate['nodes']},
                         {'building', 'space', 'asset', 'org_unit', 'duty_seat', 'escalation_policy', 'calendar_window', 'route'})
        lift = next(n for n in candidate['nodes'] if n['id'] == 'asset-lift')
        self.assertEqual(lift['provenance']['page'], 3)
        self.assertEqual(lift['provenance']['run_id'], candidate['run_id'])
        self.assertEqual(lift['provenance']['source_digest'], candidate['sources'][0]['digest'])
        with self.assertRaises(psycopg.Error), self.conn.transaction():
            self.conn.execute('UPDATE spine.graph_candidates SET compiled=\'{}\' WHERE candidate_id=%s', (candidate['candidate_id'],))

    def test_publication_requires_exact_two_scoped_seats_and_permit(self):
        candidate = self.prepare()
        permit = self.permit(candidate)
        with self.assertRaises(pipeline.Refused), self.conn.transaction():
            self.publish(candidate, permit)
        self.ratify(candidate)
        with self.assertRaises(pipeline.Refused), self.conn.transaction():
            self.publish(candidate, str(uuid.uuid4()))
        result = self.publish(candidate, permit)
        self.assertEqual(self.publish(candidate, permit), result)
        self.assertEqual(_release_in_force(self.conn.cursor(), TENANT)[0], result['release_id'])
        self.assertGreater(result['ordinal'], 0)
        from datetime import datetime,timezone
        from packages.spine.route.resolve import resolve,Assignment
        routed=resolve(self.conn.cursor(),tenant_id=TENANT,issue_class='access.vertical_transport',entities=['asset-lift'],urgency='urgent',calendar_window='business_hours',now=datetime.now(timezone.utc))
        self.assertIsInstance(routed,Assignment)
        self.assertEqual(routed.owner_ref,'desk-access')

    def test_a_forged_operator_and_ordinary_runtime_insert_cannot_publish(self):
        candidate = self.prepare()
        with self.assertRaises(pipeline.Refused), self.conn.transaction():
            pipeline.read_candidate(self.conn, tenant_id=TENANT, operator_id=self.operators['campus'], candidate_id=candidate['candidate_id'])
        for query in (
            "INSERT INTO spine.releases (release_id,kind,ratified_by,ratified_at) VALUES ('forged/graph','graph','forged',current_date)",
            "INSERT INTO spine.graph_releases (tenant_id,release_id,ontology_release,compiled_from) VALUES (%s,'meridian-ridge-graph/v0',%s,'{}')"):
            with self.assertRaises(psycopg.Error), self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.conn.execute(query, (TENANT, ONTOLOGY) if '%s' in query else None)

    def test_drift_proposes_and_new_release_creates_clocked_owned_tasks_without_changing_pin(self):
        first = self.prepare()
        self.ratify(first)
        published = self.publish(first, self.permit(first))
        card = self.conn.execute("INSERT INTO spine.cards (tenant_id,base,protect) VALUES (%s,'active','impact_assessing') RETURNING card_id", (TENANT,)).fetchone()[0]
        self.conn.execute("INSERT INTO spine.impact_snapshots (tenant_id,card_id,criteria_version,graph_release_ref,memberships_digest,threshold_versions,recipient_count) VALUES (%s,%s,'fixture',%s,'x','{}',0)", (TENANT,card,published['release_id']))
        second = self.prepare(documents('2', 'Aspen Hall revised'), first['candidate_id'])
        self.assertEqual(_release_in_force(self.conn.cursor(),TENANT)[0],published['release_id'])
        self.ratify(second)
        next_release = self.publish(second,self.permit(second))
        self.assertGreater(next_release['ordinal'], published['ordinal'])
        tasks = self.as_seat('owner',pipeline.coverage_tasks)
        self.assertEqual(len(tasks),1)
        self.assertEqual(tasks[0]['coverage'],'unknown_until_reviewed')
        self.assertEqual(tasks[0]['old_release'],published['release_id'])
        self.assertEqual(tasks[0]['owner_operator'],self.operators['owner'])
        self.assertTrue(tasks[0]['deadline'])
        from packages.spine.graph_pipeline import pinned_release
        self.assertEqual(pinned_release(self.conn.cursor(),tenant_id=TENANT,card_id=str(card),require_pin=True)[0],published['release_id'])

    def test_unsupported_fields_and_nonpositive_floor_clocks_refuse(self):
        for mutate in ('guidance_enabled','reporter_identity','appeal_enabled','notice_approval_required'):
            docs=documents()
            docs[2]['sections'][0]['rows'][0][mutate]=False
            with self.subTest(mutate=mutate),self.assertRaises(pipeline.Refused),self.conn.transaction():
                self.prepare(docs)
        docs=documents()
        docs[2]['sections'][0]['rows'][0]['ack_minutes']['urgent']=0
        with self.assertRaises(pipeline.Refused),self.conn.transaction():
            self.prepare(docs)

    def test_historical_top_date_tie_is_unresolved_and_bad_pin_never_falls_back(self):
        self.conn.execute("INSERT INTO spine.releases (release_id,kind,ratified_by,ratified_at) VALUES ('fixture/tied','graph','fixture','2026-08-03')")
        self.conn.execute("INSERT INTO spine.graph_releases (tenant_id,release_id,ontology_release,compiled_from) VALUES (%s,'fixture/tied',%s,'{}')",(TENANT,ONTOLOGY))
        with self.assertRaises(ValueError):
            _release_in_force(self.conn.cursor(),TENANT)
        with self.assertRaises(ValueError):
            pipeline.pinned_release(self.conn.cursor(),tenant_id=TENANT,card_id=str(uuid.uuid4()),require_pin=True)


    def test_revoked_authority_and_changed_digest_do_not_publish(self):
        candidate = self.prepare()
        self.ratify(candidate)
        permit = self.permit(candidate)
        with self.assertRaises(pipeline.Refused), self.conn.transaction():
            self.as_seat('campus', pipeline.ratify, candidate_id=candidate['candidate_id'],
                         section=candidate['sections'][0]['id'], candidate_digest='0'*64,
                         section_digest=candidate['sections'][0]['digest'], reason='Stale review.')
        self.conn.execute("INSERT INTO spine.graph_authority_revocations (tenant_id,authority_id,reason) SELECT tenant_id,authority_id,'Fixture revocation' FROM spine.graph_authorities WHERE tenant_id=%s AND side='libration'", (TENANT,))
        with self.assertRaisesRegex(pipeline.Refused, 'two_scoped_section_reviews_required'), self.conn.transaction():
            self.publish(candidate, permit)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_publications WHERE tenant_id=%s', (TENANT,)).fetchone()[0], 0)

    def test_direct_runtime_authority_rule_and_graph_writes_are_denied_by_the_right_guard(self):
        operator = self.operators['campus']
        statements = [
            ("INSERT INTO spine.derivation_rules (tenant_id,rule_id,description,ratified_by,ratified_at) VALUES (%s,'forged','forged','forged',current_date)", (TENANT,)),
            ("INSERT INTO spine.graph_authorities (tenant_id,operator_id,principal,side,sections,authority_ref,valid_until) VALUES (%s,%s,'spine_app','campus','[\"*\"]','forged',now()+interval '1 day')", (TENANT,operator)),
            ("INSERT INTO spine.graph_publication_permits (tenant_id,candidate_id,candidate_digest,authority_ref,control_digest,valid_until) VALUES (%s,gen_random_uuid(),'forged','forged',repeat('a',64),now()+interval '1 day')", (TENANT,)),
            ("INSERT INTO spine.graph_nodes (tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance) VALUES (%s,'meridian-ridge-graph/v0',%s,'forged','asset','Forged','asserted_fact','{}')", (TENANT,ONTOLOGY)),
            ("INSERT INTO spine.graph_edges (tenant_id,release_id,ontology_release,edge_type,src_node,dst_node,epistemic_class,provenance) VALUES (%s,'meridian-ridge-graph/v0',%s,'contains','bldg-aspen','bldg-cedar','asserted_fact','{}')", (TENANT,ONTOLOGY)),
        ]
        for statement,args in statements:
            with self.subTest(statement=statement[:45]):
                with self.assertRaises(psycopg.Error) as caught, self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self.conn.execute("SELECT set_config('app.graph_safe','true',true)")
                    self.conn.execute(statement,args)
                self.assertEqual(caught.exception.sqlstate,'42501')
                self.assertIn(caught.exception.diag.message_primary, ('graph_write_not_authorized','graph_publication_requires_publisher'))

    def test_publication_preserves_every_compiled_node_edge_and_exact_ratifier(self):
        from datetime import datetime

        candidate = self.prepare()
        self.assertFalse(candidate['diagnostics'])
        self.assertGreater(len(candidate['nodes']), 1)
        self.assertGreater(len(candidate['edges']), 1)
        self.ratify(candidate)
        prefix = getattr(self, 'prefix', 'fixture_graph')
        authorities = {}
        for side in ('campus', 'libration'):
            rows = self.conn.execute(
                "SELECT authority_id::text,operator_id::text,side FROM spine.graph_authorities "
                "WHERE tenant_id=%s AND purpose='section_review' AND principal=%s",
                (TENANT, prefix + '_' + side)).fetchall()
            self.assertEqual(len(rows), 1)
            authority, operator, stored_side = rows[0]
            self.assertEqual((operator, stored_side), (self.operators[side], side))
            authorities[side] = (authority, operator, side)
        sections = {section['id']: section['digest'] for section in candidate['sections']}
        self.assertEqual(len(sections), len(candidate['sections']))
        self.assertTrue(sections)
        expected_signatures = [
            (section, digest, *authorities[side])
            for section, digest in sections.items() for side in ('campus', 'libration')]
        stored_signatures = self.conn.execute(
            "SELECT r.section_id,r.section_digest,r.authority_id::text,a.operator_id::text,a.side "
            "FROM spine.graph_ratifications r JOIN spine.graph_authorities a "
            "ON a.tenant_id=r.tenant_id AND a.authority_id=r.authority_id "
            "WHERE r.tenant_id=%s AND r.candidate_id=%s AND r.candidate_digest=%s",
            (TENANT, candidate['candidate_id'], candidate['digest'])).fetchall()
        self.assertCountEqual(stored_signatures, expected_signatures)
        release = self.publish(candidate, self.permit(candidate))['release_id']

        def original_provenance(actual, claim):
            self.assertIsInstance(actual, dict)
            actual = actual.copy()
            ratifiers = actual.pop('ratifiers')
            self.assertIsInstance(ratifiers, list)
            identities = []
            for ratifier in ratifiers:
                self.assertIsInstance(ratifier, dict)
                self.assertEqual(set(ratifier),
                    {'authority_id', 'operator_id', 'side', 'section_digest'})
                identities.append(tuple(ratifier[key] for key in
                    ('authority_id', 'operator_id', 'side', 'section_digest')))
            section = claim['provenance']['section']
            self.assertIn(section, sections)
            self.assertCountEqual(identities,
                [(*authorities[side], sections[section]) for side in ('campus', 'libration')])
            # All original locator fields are checked; only ratifier ARRAY order is immaterial.
            return actual

        for table, columns, claims in (
                ('graph_nodes', ('tenant_id', 'release_id', 'ontology_release', 'node_kind',
                    'node_id', 'node_type', 'label', 'epistemic_class', 'provenance', 'attrs',
                    'derivation_rule', 'method_model', 'confidence', 'expiry'), candidate['nodes']),
                ('graph_edges', ('tenant_id', 'release_id', 'ontology_release', 'edge_kind',
                    'edge_type', 'src_node', 'dst_node', 'epistemic_class', 'provenance', 'attrs',
                    'derivation_rule', 'method_model', 'confidence', 'expiry'), candidate['edges'])):
            with self.subTest(table=table):
                catalog = self.conn.execute(
                    "SELECT attname FROM pg_attribute WHERE attrelid=%s::regclass "
                    "AND attnum>0 AND NOT attisdropped ORDER BY attnum", ('spine.' + table,)).fetchall()
                self.assertEqual(tuple(row[0] for row in catalog), columns)
                rows = self.conn.execute(sql.SQL(
                    'SELECT {} FROM spine.{} WHERE tenant_id=%s AND release_id=%s').format(
                    sql.SQL(',').join(map(sql.Identifier, columns)), sql.Identifier(table)),
                    (TENANT, release)).fetchall()
                if table == 'graph_nodes':
                    actual = {row[4]: row for row in rows}
                    expected = {claim['id']: claim for claim in claims}
                else:
                    actual = {(row[5], row[4], row[6]): row for row in rows}
                    expected = {(claim['src'], claim['type'], claim['dst']): claim for claim in claims}
                self.assertEqual(len(actual), len(rows))
                self.assertEqual(len(expected), len(claims))
                self.assertEqual(set(actual), set(expected))
                for key, claim in expected.items():
                    row = actual[key]
                    if table == 'graph_nodes':
                        prefix_values = (uuid.UUID(TENANT), release, candidate['ontology_release'], 'entity',
                            claim['id'], claim['type'], claim['label'], claim['class'])
                    else:
                        prefix_values = (uuid.UUID(TENANT), release, candidate['ontology_release'], 'edge',
                            claim['type'], claim['src'], claim['dst'], claim['class'])
                    self.assertEqual(row[:8], prefix_values)
                    self.assertEqual(original_provenance(row[8], claim), claim['provenance'])
                    self.assertEqual(row[9:], (claim['attrs'], None, claim['method'],
                        claim['confidence'], datetime.fromisoformat(claim['expiry'].replace('Z', '+00:00'))))

    def test_atomic_failure_leaves_no_partial_release_ordinal_or_tasks(self):
        candidate=self.prepare()
        self.ratify(candidate)
        permit=self.permit(candidate)
        self.conn.execute("CREATE FUNCTION spine.graph_fixture_fail() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'fixture_publish_failure'; END $$")
        self.conn.execute("CREATE TRIGGER graph_fixture_failure BEFORE INSERT ON spine.graph_edges FOR EACH ROW EXECUTE FUNCTION spine.graph_fixture_fail()")
        tables=('releases','graph_releases','graph_nodes','graph_edges','graph_publications','graph_ratification_heads','graph_coverage_tasks')
        before={table:self.conn.execute('SELECT count(*) FROM spine.'+table).fetchone()[0] for table in tables}
        with self.assertRaises(pipeline.Refused),self.conn.transaction():
            self.publish(candidate,permit)
        self.assertEqual(before,{table:self.conn.execute('SELECT count(*) FROM spine.'+table).fetchone()[0] for table in tables})

    def test_same_day_publications_follow_serial_ordinal_even_when_names_run_backwards(self):
        def identify(candidate, cid):
            self.conn.execute('INSERT INTO spine.graph_candidates (tenant_id,candidate_id,ontology_release,base_release,predecessor,run_id,compiled,digest,run_ms) SELECT tenant_id,%s,ontology_release,base_release,predecessor,run_id,compiled,digest,run_ms FROM spine.graph_candidates WHERE tenant_id=%s AND candidate_id=%s', (cid,TENANT,candidate['candidate_id']))
            return self.as_seat('campus',pipeline.read_candidate,candidate_id=cid)
        first=identify(self.prepare(),'ffffffff-ffff-4fff-8fff-ffffffff9006')
        self.ratify(first)
        older=self.publish(first,self.permit(first))
        second=identify(self.prepare(documents('2','Aspen revised')), '00000000-0000-4000-8000-000000009006')
        self.ratify(second)
        newer=self.publish(second,self.permit(second))
        self.assertLess(newer['release_id'],older['release_id'])
        self.assertGreater(newer['ordinal'],older['ordinal'])
        self.assertEqual(_release_in_force(self.conn.cursor(),TENANT)[0],newer['release_id'])

    def test_publisher_is_not_a_runtime_membership_and_cannot_rewrite_its_guard(self):
        self.assertEqual(self.conn.execute("SELECT rolsuper,rolbypassrls,rolcreaterole,rolcanlogin FROM pg_roles WHERE rolname='spine_graph_publisher'").fetchone(),(False,False,False,False))
        self.assertEqual(self.conn.execute("SELECT count(*) FROM pg_auth_members WHERE roleid='spine_graph_publisher'::regrole").fetchone()[0],0)
        self.assertEqual(self.conn.execute("SELECT bool_or(prosecdef) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='graph_build' AND proname IN ('write_guard','live_insert_guard')").fetchone()[0],False)
        with self.assertRaises(psycopg.Error),self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_graph_publisher')
            self.conn.execute('ALTER FUNCTION graph_build.live_insert_guard() OWNER TO spine_graph_publisher')

    def test_review_deadline_escalates_once_and_disposition_does_not_rewrite_it(self):
        candidate=self.prepare()
        self.ratify(candidate)
        release=self.publish(candidate,self.permit(candidate))['release_id']
        card=self.conn.execute("INSERT INTO spine.cards (tenant_id,base,protect) VALUES (%s,'active','impact_assessing') RETURNING card_id",(TENANT,)).fetchone()[0]
        task=self.conn.execute("INSERT INTO spine.graph_coverage_tasks (tenant_id,card_id,episode_at,old_release,new_release,owner_operator,next_operator,deadline,policy_id,changes) SELECT %s,%s,now(),%s,%s,owner_operator,next_operator,now()-interval '1 minute',policy_id,'{}' FROM spine.graph_coverage_policies WHERE tenant_id=%s RETURNING task_id,deadline",(TENANT,card,release,release,TENANT)).fetchone()
        self.assertEqual(self.sweep()['escalated'],1)
        self.assertEqual(self.sweep()['escalated'],0)
        self.as_seat('next',pipeline.disposition,task_id=str(task[0]),reason='Reviewed unknown coverage; audience remains unchanged pending its own approval.')
        self.assertEqual(self.conn.execute('SELECT deadline FROM spine.graph_coverage_tasks WHERE tenant_id=%s AND task_id=%s',(TENANT,task[0])).fetchone()[0],task[1])
        self.assertEqual(self.as_seat('owner',pipeline.coverage_tasks),[])


    def test_string_fields_finite_expiry_and_every_source_hash_are_checked(self):
        import hashlib
        candidate=self.prepare()
        self.assertEqual(hashlib.sha256(candidate['canonical_json'].encode()).hexdigest(),candidate['digest'])
        for source in candidate['source_documents']:
            self.assertEqual(hashlib.sha256(source['canonical_json'].encode()).hexdigest(),source['digest'])
        for bad in (False,123):
            docs=documents()
            docs[0]['sections'][0]['rows'][0]['id']=bad
            with self.subTest(bad=bad),self.assertRaises(pipeline.Refused),self.conn.transaction():
                self.prepare(docs)
        docs=documents()
        docs[0]['valid_until']='infinity'
        with self.assertRaises(pipeline.Refused),self.conn.transaction():
            self.prepare(docs)
        for assertion in candidate['nodes']+candidate['edges']:
            self.assertEqual(assertion['class'],'asserted_fact')
            self.assertEqual(assertion['method'],'typed-document/v1')
            self.assertEqual(assertion['confidence'],1)
            self.assertTrue(assertion['expiry'])
            self.assertTrue(assertion['provenance']['source_digest'])
            self.assertTrue(assertion['provenance']['section'])

    def test_source_expiry_opens_owned_clocked_work_without_filtering_the_pinned_graph(self):
        # Explicit administrative fixture of an already-expired source, rather
        # than a timing test that bets on publication finishing before a timer.
        release='fixture-expired-graph/v1'
        self.conn.execute("INSERT INTO spine.releases (release_id,kind,ratified_by,ratified_at,note) VALUES (%s,'graph','isolated fixture','2026-08-04','Expired fictional source fixture')",(release,))
        self.conn.execute("INSERT INTO spine.graph_releases (tenant_id,release_id,ontology_release,compiled_from) VALUES (%s,%s,%s,%s)",(TENANT,release,ONTOLOGY,self.fixture_watch()))
        expiry=self.conn.execute("INSERT INTO spine.graph_nodes (tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance,method_model,confidence,expiry) VALUES (%s,%s,%s,'expired-building','building','Expired fixture building','asserted_fact','{}','typed-document/v1',1,now()-interval '5 hours') RETURNING expiry",(TENANT,release,ONTOLOGY)).fetchone()[0]
        card=self.conn.execute("INSERT INTO spine.cards (tenant_id,base,protect) VALUES (%s,'active','impact_assessing') RETURNING card_id",(TENANT,)).fetchone()[0]
        self.conn.execute("INSERT INTO spine.impact_snapshots (tenant_id,card_id,criteria_version,graph_release_ref,memberships_digest,threshold_versions,recipient_count) VALUES (%s,%s,'fixture',%s,'x','{}',0)",(TENANT,card,release))
        self.assertEqual(self.sweep()['escalated'],1)
        task=self.as_seat('owner',pipeline.coverage_tasks)[0]
        self.assertEqual(task['kind'],'expired_source')
        self.assertEqual(task['changes']['since'],expiry.isoformat())
        self.assertEqual(task['old_release'],release)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM graph.nodes WHERE tenant_id=%s AND release_id=%s',(TENANT,release)).fetchone()[0],1)
        self.assertEqual(pipeline.pinned_release(self.conn.cursor(),tenant_id=TENANT,card_id=str(card),require_pin=True)[0],release)

    def test_correction_snapshots_do_not_replace_or_invent_a_normal_pin(self):
        card=self.conn.execute("INSERT INTO spine.cards (tenant_id,base,protect) VALUES (%s,'active','impact_assessing') RETURNING card_id",(TENANT,)).fetchone()[0]
        self.conn.execute("INSERT INTO spine.impact_snapshots (tenant_id,card_id,criteria_version,graph_release_ref,memberships_digest,threshold_versions,recipient_count,harm_correction) VALUES (%s,%s,'fixture','meridian-ridge-graph/v0','x','{}',0,true)",(TENANT,card))
        with self.assertRaises(ValueError):
            pipeline.pinned_release(self.conn.cursor(),tenant_id=TENANT,card_id=str(card))
        self.conn.execute("INSERT INTO spine.impact_snapshots (tenant_id,card_id,criteria_version,graph_release_ref,memberships_digest,threshold_versions,recipient_count) VALUES (%s,%s,'fixture','meridian-ridge-graph/v0','x','{}',0)",(TENANT,card))
        self.assertEqual(pipeline.pinned_release(self.conn.cursor(),tenant_id=TENANT,card_id=str(card),require_pin=True)[0],'meridian-ridge-graph/v0')


    def test_edge_only_source_expiry_blocks_publication_and_opens_owned_work_on_the_pinned_release(self):
        expiry=self.conn.execute("SELECT clock_timestamp()+interval '30 seconds'").fetchone()[0]
        docs=documents()
        docs[3]['valid_until']=expiry.isoformat()
        first=self.prepare(docs)
        self.ratify(first)
        release=self.publish(first,self.permit(first))['release_id']
        card=self.conn.execute("INSERT INTO spine.cards (tenant_id,base,protect) VALUES (%s,'active','impact_assessing') RETURNING card_id",(TENANT,)).fetchone()[0]
        self.conn.execute("INSERT INTO spine.impact_snapshots (tenant_id,card_id,criteria_version,graph_release_ref,memberships_digest,threshold_versions,recipient_count) VALUES (%s,%s,'fixture',%s,'x','{}',0)",(TENANT,card,release))
        revised=documents('2','Aspen revision awaiting publication')
        revised[3]['valid_until']=expiry.isoformat()
        second=self.prepare(revised)
        self.ratify(second)
        permit=self.permit(second)
        # Wait for the actual DB-owned assertion clock, rather than mocking
        # validation or mutating an immutable published assertion.
        self.conn.execute("SELECT pg_sleep(greatest(0,extract(epoch FROM %s::timestamptz-clock_timestamp())+.02))",(expiry,))
        with self.assertRaisesRegex(pipeline.Refused,'release_validation_failed'),self.conn.transaction():
            self.publish(second,permit)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_nodes WHERE tenant_id=%s AND release_id=%s AND expiry<=clock_timestamp()',(TENANT,release)).fetchone()[0],0)
        self.assertGreater(self.conn.execute('SELECT count(*) FROM spine.graph_edges WHERE tenant_id=%s AND release_id=%s AND expiry<=clock_timestamp()',(TENANT,release)).fetchone()[0],0)
        self.sweep()
        tasks=self.as_seat('owner',pipeline.coverage_tasks)
        self.assertEqual(len(tasks),1)
        self.assertEqual(tasks[0]['kind'],'expired_source')
        self.assertEqual(tasks[0]['old_release'],release)
        self.assertEqual(pipeline.pinned_release(self.conn.cursor(),tenant_id=TENANT,card_id=str(card),require_pin=True)[0],release)
        self.assertGreater(self.conn.execute('SELECT count(*) FROM graph.edges WHERE tenant_id=%s AND release_id=%s',(TENANT,release)).fetchone()[0],0)


class PublicationAssessmentRace(unittest.TestCase):
    """Both lock orders, with an invisible first snapshot and a new card."""
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn=psycopg.connect(db_util.DSN,autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(TENANT,))
    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.extra_roles=[]
        self.prefix='fg_'+uuid.uuid4().hex[:10]
        self.operators=provision(self.conn,self.prefix)
        principal=self.prefix+'_other'
        self.conn.execute(sql.SQL('CREATE ROLE {} NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEROLE NOCREATEDB').format(sql.Identifier(principal)))
        self.conn.execute(sql.SQL('GRANT USAGE ON SCHEMA spine,graph_build TO {}').format(sql.Identifier(principal)))
        self.conn.execute(sql.SQL('GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA graph_build TO {}').format(sql.Identifier(principal)))
        op=self.conn.execute("INSERT INTO spine.operators (tenant_id,handle,display_name,password_hash) SELECT %s,%s,'Independent fictional other reviewer',password_hash FROM spine.operators WHERE tenant_id=%s LIMIT 1 RETURNING operator_id",(TENANT,self.prefix+'-other',TENANT)).fetchone()[0]
        self.operators['other']=str(op)
        self.conn.execute("INSERT INTO spine.graph_authorities (tenant_id,operator_id,principal,side,sections,authority_ref,valid_until) VALUES (%s,%s,%s,'campus','[\"*\"]','isolated independent race authority',now()+interval '1 day')",(TENANT,op,principal))

    def tearDown(self):
        # Remove only test-owned role grants. Append-only authority/revocation
        # history stays in the isolated database until its final teardown.
        for name in [self.prefix+'_'+side for side in ('campus','libration','owner','next','other')]+self.extra_roles:
            principal=sql.Identifier(name)
            self.conn.execute(sql.SQL('DROP OWNED BY {}').format(principal))
            self.conn.execute(sql.SQL('DROP ROLE {}').format(principal))

    def connection(self, side=None):
        conn=psycopg.connect(db_util.DSN,autocommit=True)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)",(TENANT,))
        if side:
            conn.execute(sql.SQL('SET SESSION AUTHORIZATION {}').format(sql.Identifier(self.prefix+'_'+side)))
        return conn

    def _http_preflight_race(self, change):
        import contextlib
        import os
        import threading
        from unittest.mock import patch
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        from packages.spine.api import session
        state=Compilation();state.conn=self.conn;state.operators=self.operators;state.prefix=self.prefix
        card=state.pinned_card('meridian-ridge-graph/v0')
        candidate=state.prepare(documents('http-'+change));state.ratify(candidate);permit=state.permit(candidate)
        actors={op:(self.prefix+'_'+side,'owned_task' if side in ('owner','next') else 'section_review') for side,op in self.operators.items()}
        original_publish=pipeline.publish
        ready=threading.Event();resume=threading.Event();paused=False;results=[];failures=[]
        @contextlib.contextmanager
        def actor_connection(operator, *, purpose='section_review'):
            actor=actors.get(operator.operator_id)
            if actor is None or actor[1]!=purpose:raise pipeline.Refused('graph_task_unconfigured' if purpose=='owned_task' else 'graph_signer_unconfigured')
            conn=psycopg.connect(db_util.DSN,autocommit=True)
            conn.execute("SELECT set_config('app.tenant_id',%s,false)",(TENANT,))
            conn.execute(sql.SQL('SET SESSION AUTHORIZATION {}').format(sql.Identifier(actor[0])))
            try:yield conn
            finally:conn.close()
        @contextlib.contextmanager
        def identity_connection():yield self.conn
        def paused_publish(conn,**kwargs):
            nonlocal paused
            if not paused:
                paused=True;ready.set()
                if not resume.wait(30):raise AssertionError('fixture never released publication after actual preflights')
            return original_publish(conn,**kwargs)
        body={'candidate_digest':candidate['digest'],'permit_id':permit}
        path='/api/console/graph/candidates/'+candidate['candidate_id']+'/publish'
        with patch.dict(os.environ,{'SPINE_TENANT_ID':TENANT}),patch.object(session,'_conn',identity_connection),patch.object(pipeline,'connection',actor_connection),patch.object(pipeline,'publish',paused_publish),TestClient(app) as client:
            handle=self.conn.execute('SELECT handle FROM spine.operators WHERE tenant_id=%s AND operator_id=%s',(TENANT,self.operators['campus'])).fetchone()[0]
            login=client.post('/api/console/session/login',json={'handle':handle,'password':'meridian-sandbox'})
            self.assertEqual(login.status_code,200,login.text)
            def request():
                try:results.append(client.post(path,json=body))
                except BaseException as exc:failures.append(exc)
            thread=threading.Thread(target=request);thread.start()
            try:
                self.assertTrue(ready.wait(30))
                receipts=self.conn.execute('SELECT receipt_id,authority_id,principal FROM spine.graph_task_preflights WHERE tenant_id=%s AND candidate_id=%s ORDER BY principal',(TENANT,candidate['candidate_id'])).fetchall()
                self.assertEqual(len(receipts),2)
                live_before=[self.conn.execute(query,(TENANT,)).fetchone()[0] for query in ('SELECT count(*) FROM spine.graph_releases WHERE tenant_id=%s','SELECT coalesce(max(ordinal),0) FROM spine.graph_ratification_heads WHERE tenant_id=%s','SELECT count(*) FROM spine.graph_coverage_tasks WHERE tenant_id=%s')]
                expected_owners=(self.operators['owner'],self.operators['next'])
                if change=='policy':
                    newops=[]
                    for label in ('policyowner','policynext'):
                        newops.append(provision_task(self.conn,label,self.prefix));self.extra_roles.append(self.prefix+'_'+label)
                    self.conn.execute('INSERT INTO spine.graph_coverage_policies(tenant_id,version,owner_operator,next_operator) SELECT %s,max(version)+1,%s,%s FROM spine.graph_coverage_policies WHERE tenant_id=%s',(TENANT,*newops,TENANT))
                    expected_owners=tuple(newops)
                elif change=='capability':
                    self.conn.execute(sql.SQL('REVOKE EXECUTE ON FUNCTION graph_build.disposition(uuid,uuid,uuid,text) FROM {}').format(sql.Identifier(self.prefix+'_owner')))
                else:
                    old=self.conn.execute("SELECT authority_id FROM spine.graph_authorities WHERE tenant_id=%s AND operator_id=%s AND purpose='owned_task'",(TENANT,self.operators['owner'])).fetchone()[0]
                    self.conn.execute("INSERT INTO spine.graph_authority_revocations(tenant_id,authority_id,reason) VALUES(%s,%s,'Isolated exact-grant rotation')",(TENANT,old))
                    principal=self.prefix+'_owner'
                    if change=='principal':
                        principal=self.prefix+'_rotated_owner';self.extra_roles.append(principal)
                        self.conn.execute(sql.SQL('CREATE ROLE {} NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEROLE NOCREATEDB').format(sql.Identifier(principal)))
                        self.conn.execute(sql.SQL('GRANT USAGE ON SCHEMA spine,graph_build TO {}').format(sql.Identifier(principal)))
                        for sig in ('coverage_tasks(uuid,uuid)','task_context(uuid,uuid,uuid)','disposition(uuid,uuid,uuid,text)','task_preflight(uuid,uuid,uuid,uuid,text,uuid)'):
                            self.conn.execute(sql.SQL('GRANT EXECUTE ON FUNCTION graph_build.'+sig+' TO {}').format(sql.Identifier(principal)))
                        actors[self.operators['owner']]=(principal,'owned_task')
                    self.conn.execute("INSERT INTO spine.graph_authorities(tenant_id,operator_id,principal,purpose,side,sections,authority_ref,valid_until) VALUES(%s,%s,%s,'owned_task',NULL,'[]','Isolated replacement grant',clock_timestamp()+interval '1 day')",(TENANT,self.operators['owner'],principal))
                resume.set();thread.join(30);self.assertFalse(thread.is_alive());self.assertEqual(failures,[])
                self.assertEqual(results[0].status_code,409,results[0].text)
                self.assertEqual(results[0].json()['detail'],'coverage_policy_changed' if change=='policy' else 'stale_task_preflight')
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_publications WHERE tenant_id=%s AND candidate_id=%s',(TENANT,candidate['candidate_id'])).fetchone()[0],0)
                live_after=[self.conn.execute(query,(TENANT,)).fetchone()[0] for query in ('SELECT count(*) FROM spine.graph_releases WHERE tenant_id=%s','SELECT coalesce(max(ordinal),0) FROM spine.graph_ratification_heads WHERE tenant_id=%s','SELECT count(*) FROM spine.graph_coverage_tasks WHERE tenant_id=%s')]
                self.assertEqual(live_after,live_before)
                if change=='policy':
                    denied=client.post(path,json=body);self.assertEqual(denied.status_code,503,denied.text)
                    self.assertEqual(denied.json()['detail'],'graph_task_unconfigured')
                    for op,label in zip(newops,('policyowner','policynext')):actors[op]=(self.prefix+'_'+label,'owned_task')
                elif change=='capability':
                    denied=client.post(path,json=body);self.assertEqual(denied.status_code,409,denied.text)
                    self.assertEqual(denied.json()['detail'],'coverage_owner_chain_unavailable')
                    self.conn.execute(sql.SQL('GRANT EXECUTE ON FUNCTION graph_build.disposition(uuid,uuid,uuid,text) TO {}').format(sql.Identifier(self.prefix+'_owner')))
                else:
                    # Refreshing only the unaffected next actor cannot rescue
                    # the original owner's withdrawn exact receipt.
                    snapshot=state.as_seat('campus',pipeline.coverage_readiness,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit)
                    fresh_next=state.as_seat('next',pipeline.task_preflight,coverage_policy_id=snapshot['policy_id'],candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit)
                    old_owner=next(str(row[0]) for row in receipts if row[2]==self.prefix+'_owner')
                    with self.assertRaisesRegex(pipeline.Refused,'stale_task_preflight'),self.conn.transaction():
                        state.as_seat('campus',original_publish,candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,coverage_policy_id=snapshot['policy_id'],owner_receipt=old_owner,next_receipt=fresh_next)
                accepted=client.post(path,json=body);self.assertEqual(accepted.status_code,200,accepted.text)
                task=self.conn.execute('SELECT owner_operator::text,next_operator::text FROM spine.graph_coverage_tasks WHERE tenant_id=%s AND card_id=%s AND new_release=%s',(TENANT,card,accepted.json()['release_id'])).fetchone()
                self.assertEqual(task,expected_owners)
                count=self.conn.execute('SELECT count(*) FROM spine.graph_task_preflights WHERE tenant_id=%s AND candidate_id=%s',(TENANT,candidate['candidate_id'])).fetchone()[0]
                actors.pop(expected_owners[0]);actors.pop(expected_owners[1])
                replay=client.post(path,json=body);self.assertEqual(replay.status_code,200,replay.text);self.assertEqual(replay.json(),accepted.json())
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_task_preflights WHERE tenant_id=%s AND candidate_id=%s',(TENANT,candidate['candidate_id'])).fetchone()[0],count)
            finally:resume.set();thread.join(30)

    def test_http_preflight_binds_exact_policy_before_real_publication(self):self._http_preflight_race('policy')
    def test_http_preflight_binds_same_operator_principal_rotation(self):self._http_preflight_race('principal')
    def test_http_preflight_binds_same_operator_grant_rotation(self):self._http_preflight_race('grant')
    def test_http_preflight_refuses_actual_capability_loss_before_publication(self):self._http_preflight_race('capability')

    def test_policy_append_waits_behind_publication_bound_to_its_preflight(self):
        import threading
        import time
        state=Compilation();state.conn=self.conn;state.operators=self.operators;state.prefix=self.prefix
        card=state.pinned_card('meridian-ridge-graph/v0')
        candidate=state.prepare(documents('policy-lock'));state.ratify(candidate);permit=state.permit(candidate)
        bound=state.publication_args(candidate,permit)
        publisher=self.connection('campus');appender=self.connection();failures=[]
        def append():
            try:appender.execute('INSERT INTO spine.graph_coverage_policies(tenant_id,version,owner_operator,next_operator) SELECT %s,max(version)+1,%s,%s FROM spine.graph_coverage_policies WHERE tenant_id=%s',(TENANT,self.operators['next'],self.operators['owner'],TENANT))
            except BaseException as exc:failures.append(exc)
        thread=threading.Thread(target=append)
        try:
            with publisher.transaction():
                publisher.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s::uuid::text,9006))',(TENANT,))
                thread.start();until=time.monotonic()+30
                while time.monotonic()<until:
                    row=self.conn.execute('SELECT wait_event FROM pg_stat_activity WHERE pid=%s',(appender.info.backend_pid,)).fetchone()
                    if row and row[0]=='advisory':break
                    time.sleep(.02)
                else:self.fail('policy append did not genuinely wait behind publication')
                released=pipeline.publish(publisher,tenant_id=TENANT,operator_id=self.operators['campus'],candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,**bound)
            thread.join(30);self.assertFalse(thread.is_alive());self.assertEqual(failures,[])
            task=self.conn.execute('SELECT owner_operator::text,next_operator::text,policy_id::text FROM spine.graph_coverage_tasks WHERE tenant_id=%s AND card_id=%s AND new_release=%s',(TENANT,card,released['release_id'])).fetchone()
            self.assertEqual(task,(self.operators['owner'],self.operators['next'],bound['coverage_policy_id']))
        finally:
            if thread.ident is not None:thread.join(30)
            publisher.close();appender.close()

    def test_both_orders_serialize_the_pin_and_publication_including_a_new_card(self):
        import threading
        import time
        from datetime import datetime,timezone
        from unittest.mock import patch
        from packages.spine.notify.draft import _assess

        state=Compilation()
        state.conn=self.conn
        state.operators=self.operators;state.prefix=self.prefix
        first=state.prepare()
        state.ratify(first)
        initial=state.publish(first,state.permit(first))
        candidate=state.prepare(documents('2','Aspen second'))
        state.ratify(candidate)
        permit=state.permit(candidate)
        card=str(self.conn.execute("INSERT INTO spine.cards (tenant_id,base,protect) VALUES (%s,'active','impact_assessing') RETURNING card_id",(TENANT,)).fetchone()[0])
        failures=[]
        assessment_selected=threading.Event()
        release_assessment=threading.Event()
        real_pin=pipeline.pinned_release
        a=self.connection()
        b=self.connection('campus')

        def wait_on_advisory(conn):
            until=time.monotonic()+30
            while time.monotonic()<until:
                row=self.conn.execute('SELECT wait_event FROM pg_stat_activity WHERE pid=%s',(conn.info.backend_pid,)).fetchone()
                if row and row[0]=='advisory':
                    return
                time.sleep(.02)
            self.fail('the competing operation never reached the shared DB advisory lock')

        def paused_pin(cur,**kwargs):
            result=real_pin(cur,**kwargs)
            assessment_selected.set()
            if not release_assessment.wait(30):
                raise AssertionError('fixture failed to release the first assessment')
            return result

        def assess(conn,card_id):
            try:
                _assess(conn,tenant_id=TENANT,card_id=card_id,entities=['asset-lift'],now=datetime.now(timezone.utc))
            except BaseException as exc:
                failures.append(exc)

        bound=state.publication_args(candidate,permit)

        def publish(conn,candidate,permit):
            try:
                pipeline.publish(conn,tenant_id=TENANT,operator_id=self.operators['campus'],candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,**bound)
            except BaseException as exc:
                failures.append(exc)

        try:
            # The first assessment has chosen the old graph, and its snapshot
            # does not yet exist, when the publisher reaches the DB lock.
            with patch.object(pipeline,'pinned_release',paused_pin):
                assessor=threading.Thread(target=assess,args=(a,card))
                publisher=threading.Thread(target=publish,args=(b,candidate,permit))
                assessor.start()
                self.assertTrue(assessment_selected.wait(30))
                publisher.start()
                wait_on_advisory(b)
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id=%s AND card_id=%s',(TENANT,card)).fetchone()[0],0)
                release_assessment.set()
                assessor.join(30); publisher.join(30)
                self.assertFalse(assessor.is_alive() or publisher.is_alive())
            self.assertEqual(failures,[])
            self.assertEqual(self.conn.execute('SELECT graph_release_ref FROM spine.impact_snapshots WHERE tenant_id=%s AND card_id=%s',(TENANT,card)).fetchone()[0],initial['release_id'])
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_coverage_tasks WHERE tenant_id=%s AND card_id=%s',(TENANT,card)).fetchone()[0],1)

            # The publisher owns the head first. Insert a genuinely new card
            # after its transaction begins, then start its first assessment.
            third=state.prepare(documents('3','Aspen third'))
            state.ratify(third)
            permit3=state.permit(third)
            bound=state.publication_args(third,permit3)
            publisher_locked=threading.Event()
            release_publisher=threading.Event()
            def paused_publish():
                try:
                    with b.transaction():
                        b.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s::uuid::text,9006))',(TENANT,))
                        publisher_locked.set()
                        if not release_publisher.wait(30):
                            raise AssertionError('fixture failed to release publisher')
                        publish(b,third,permit3)
                except BaseException as exc:
                    failures.append(exc)
            publisher=threading.Thread(target=paused_publish)
            publisher.start()
            self.assertTrue(publisher_locked.wait(30))
            new_card=str(self.conn.execute("INSERT INTO spine.cards (tenant_id,base,protect) VALUES (%s,'active','impact_assessing') RETURNING card_id",(TENANT,)).fetchone()[0])
            assessor=threading.Thread(target=assess,args=(a,new_card))
            assessor.start()
            wait_on_advisory(a)
            release_publisher.set()
            publisher.join(30); assessor.join(30)
            self.assertFalse(assessor.is_alive() or publisher.is_alive())
            self.assertEqual(failures,[])
            current=_release_in_force(self.conn.cursor(),TENANT)[0]
            self.assertEqual(self.conn.execute('SELECT graph_release_ref FROM spine.impact_snapshots WHERE tenant_id=%s AND card_id=%s',(TENANT,new_card)).fetchone()[0],current)
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_coverage_tasks WHERE tenant_id=%s AND card_id=%s',(TENANT,new_card)).fetchone()[0],0)
        finally:
            release_assessment.set()
            if 'release_publisher' in locals():
                release_publisher.set()
            a.close(); b.close()


    def test_waiting_actor_rechecks_revocation_and_operator_activation(self):
        import threading
        import time
        state=Compilation()
        state.conn=self.conn; state.operators=self.operators;state.prefix=self.prefix
        for target, change in (
            ('other', 'disabled'), ('campus', 'revoked')):
            candidate=state.prepare(documents('wait-'+change,'Aspen '+change))
            state.ratify(candidate)
            # Preserve two currently valid signatures after the invoking
            # campus principal is revoked: the other campus seat + Libration.
            if change=='revoked':
                for section in candidate['sections']:
                    state.as_seat('other',pipeline.ratify,candidate_id=candidate['candidate_id'],section=section['id'],candidate_digest=candidate['digest'],section_digest=section['digest'],reason='Independent fictional campus section review.')
            permit=state.permit(candidate)
            bound=state.publication_args(candidate,permit)
            blocker=self.connection()
            actor=self.connection(target)
            failures=[]
            try:
                with blocker.transaction():
                    if change=='disabled':
                        blocker.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s',(TENANT,self.operators[target]))
                    else:
                        blocker.execute("INSERT INTO spine.graph_authority_revocations (tenant_id,authority_id,reason) SELECT tenant_id,authority_id,'Isolated revocation' FROM spine.graph_authorities WHERE tenant_id=%s AND operator_id=%s",(TENANT,self.operators[target]))
                    def attempt():
                        try:
                            pipeline.publish(actor,tenant_id=TENANT,operator_id=self.operators[target],candidate_id=candidate['candidate_id'],candidate_digest=candidate['digest'],permit_id=permit,**bound)
                        except BaseException as exc:
                            failures.append(exc)
                    thread=threading.Thread(target=attempt)
                    thread.start()
                    until=time.monotonic()+30
                    while time.monotonic()<until:
                        row=self.conn.execute('SELECT wait_event FROM pg_stat_activity WHERE pid=%s',(actor.info.backend_pid,)).fetchone()
                        if row and row[0]=='advisory':
                            break
                        time.sleep(.02)
                    else:
                        self.fail('publisher did not genuinely wait behind authority/state change')
                thread.join(30)
                self.assertFalse(thread.is_alive())
                self.assertEqual(len(failures),1)
                self.assertIsInstance(failures[0],pipeline.Refused)
                self.assertIn(str(failures[0]),('graph_seat_not_authorized','graph_operation_refused'))
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.graph_publications WHERE tenant_id=%s AND candidate_id=%s',(TENANT,candidate['candidate_id'])).fetchone()[0],0)
            finally:
                blocker.close(); actor.close()
                if change=='disabled':
                    self.conn.execute('UPDATE spine.operators SET active=true WHERE tenant_id=%s AND operator_id=%s',(TENANT,self.operators[target]))

    def test_z_waited_task_owner_revocation_refuses_then_next_actor_keeps_clock(self):
        import threading
        import time
        state=Compilation();state.conn=self.conn;state.operators=self.operators;state.prefix=self.prefix
        first=state.prepare(documents('task-race-first'));state.ratify(first);release=state.publish(first,state.permit(first))['release_id']
        card=state.pinned_card(release)
        second=state.prepare(documents('task-race-next','Task race revision'));state.ratify(second);state.publish(second,state.permit(second))
        task=next(t for t in state.as_seat('owner',pipeline.coverage_tasks) if t['card_id']==card)
        blocker=self.connection();actor=self.connection('owner');failures=[]
        try:
            with blocker.transaction():
                blocker.execute("INSERT INTO spine.graph_authority_revocations (tenant_id,authority_id,reason) SELECT tenant_id,authority_id,'Isolated task revocation' FROM spine.graph_authorities WHERE tenant_id=%s AND operator_id=%s AND purpose='owned_task'",(TENANT,self.operators['owner']))
                def attempt():
                    try:pipeline.disposition(actor,tenant_id=TENANT,operator_id=self.operators['owner'],task_id=task['task_id'],reason='Must not complete after waited revocation')
                    except BaseException as exc:failures.append(exc)
                thread=threading.Thread(target=attempt);thread.start()
                until=time.monotonic()+30
                while time.monotonic()<until:
                    row=self.conn.execute('SELECT wait_event FROM pg_stat_activity WHERE pid=%s',(actor.info.backend_pid,)).fetchone()
                    if row and row[0]=='advisory':break
                    time.sleep(.02)
                else:self.fail('task actor never genuinely waited behind revocation')
            thread.join(30);self.assertFalse(thread.is_alive());self.assertEqual(len(failures),1)
            self.assertIsInstance(failures[0],pipeline.Refused);self.assertEqual(str(failures[0]),'graph_task_seat_not_authorized')
            state.sweep()
            after=next(t for t in state.as_seat('next',pipeline.coverage_tasks) if t['task_id']==task['task_id'])
            self.assertTrue(after['escalated']);self.assertEqual(after['deadline'],task['deadline'])
            state.as_seat('next',pipeline.disposition,task_id=task['task_id'],reason='Available next task-only actor completed the unchanged duty.')
        finally:blocker.close();actor.close()


if __name__ == '__main__':
    unittest.main()
