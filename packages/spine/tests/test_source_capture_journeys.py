"""6030 actual fictional source journeys; ALL UNRUN, private source only.

Qualification must supply an isolated, exact composed schema (6024 successor,
selected H/5734/5758/5764/5778/5928 leaves). This module never provisions a DB,
applies migrations, registers invented schema hashes or hides absence in skips.
Existing runtime fixture supplies explicit fictional genesis and public test keys;
actual login/session/API/scoped command/performer code remains intact. No claim
against arbitrary writing SQL credentials, physical reach or real socket loss.
"""
from contextlib import contextmanager
from datetime import datetime, timezone
import copy
import hashlib
import importlib
import json
import os
import time
import unittest
from unittest import mock
from uuid import UUID, uuid4

import psycopg
from packages.spine.tests import db_util
from packages.spine.tests import test_command_runtime as rt
from packages.spine.tests import test_holds_commands as holds_fixture
from packages.spine.tests import test_restore_reach as reach_fixture
from packages.spine.api import session, report_surface
from packages.spine.escalation import sweep_stale
from packages.spine.paging import sweep_pages
from packages.spine.notify.restore_reach import open_restore_reach_tasks
from packages.spine.store.fold import fold_staging
from packages.spine.proof.source_coverage import inspect_source_coverage
from packages.spine.triage import handoff


class _SemanticReadCursor:
    """Read-only producer-shaped mutant over actual committed fictional rows.

    Keep typed capture/source columns intact. Change one duplicated payload
    meaning across capture/stage/event and regenerate valid canonical bytes and
    row hash. This exercises the public reader, not SQL guard acceptance. It
    never mutates a DB row or assumes a dependency/source_fact representation.
    """
    def __init__(self, raw, stage, change):
        self.raw, self.stage, self.change, self.query = raw, str(stage), change, ''

    def __enter__(self):
        self.raw.__enter__()
        return self

    def __exit__(self, *args):
        return self.raw.__exit__(*args)

    def __getattr__(self, name):
        return getattr(self.raw, name)

    def execute(self, query, *args, **kwargs):
        self.query = str(query)
        self.raw.execute(query, *args, **kwargs)
        return self

    def _row(self, row):
        if row is None or self.raw.description is None:
            return row
        names = [d.name for d in self.raw.description]
        if 'payload' not in names:
            return row
        values = list(copy.deepcopy(row))
        item = dict(zip(names, values))
        payload = item['payload']
        # Event queries themselves contain an EXISTS on event_staging; classify
        # by returned canonical columns FIRST so a valid-hash mutant is truly
        # propagated to the event, rather than merely becoming a missing match.
        if 'FROM spine.events' in self.query and 'canonical_bytes' in names:
            # Exact capture observation identity is carried by its payload;
            # source events with other literals are left byte-for-byte intact.
            if item.get('literal') == 'page_source.captured' and payload.get('subject_id') == self.change.root and payload.get('revision') == self.change.revision:
                changed = self.change(payload)
                values[names.index('payload')] = changed
                envelope = {'tenant_id':str(item['tenant_id']), 'seq':item['seq'],
                    'card_id':str(item['card_id']) if item['card_id'] else None,
                    'literal':item['literal'], 'actor':{'type':item['actor_type'],'ref':item['actor_ref']},
                    'payload':changed}
                canonical = json.dumps(envelope, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
                previous = bytes(item['prev_hash']) if item['prev_hash'] else b''
                values[names.index('canonical_bytes')] = canonical
                values[names.index('row_hash')] = hashlib.sha256(previous+canonical).digest()
        elif 'FROM spine.page_source_captures' in self.query or 'FROM spine.event_staging' in self.query:
            if str(item.get('staging_id')) == self.stage:
                values[names.index('payload')] = self.change(payload)
        return tuple(values)

    def fetchone(self):
        return self._row(self.raw.fetchone())

    def fetchall(self):
        return [self._row(row) for row in self.raw.fetchall()]


class _SemanticReadConnection:
    def __init__(self, raw, stage, change):
        self.raw, self.stage, self.change = raw, stage, change

    def __getattr__(self, name):
        return getattr(self.raw, name)

    def cursor(self, *args, **kwargs):
        return _SemanticReadCursor(self.raw.cursor(*args, **kwargs), self.stage, self.change)


class SourceCaptureJourneys(rt._RuntimeFixtureCustody, unittest.TestCase):
    """One fresh synthetic campus and owned API lifespan per method.

    Reuse fixture methods, not its TestCase inheritance: its old tests are not
    rediscovered/countable here. No database/container startup is borrowed.
    """
    @classmethod
    def setUpClass(cls):
        if os.environ.get('SOURCE_CAPTURE_JOURNEYS_AUTHORIZED') != 'isolated-qualification':
            raise RuntimeError('6030 UNRUN: separate exact isolated qualification required')
        dsn = os.environ['SOURCE_CAPTURE_JOURNEYS_DSN']
        patcher = mock.patch.object(db_util, 'DSN', dsn)
        patcher.start()
        cls.addClassCleanup(patcher.stop)
        cls._check_runtime_custody()

    add_operator = rt.CommandRuntimePostgresTest.add_operator
    login = rt.CommandRuntimePostgresTest.login
    new_client = rt.CommandRuntimePostgresTest.new_client
    connection = rt.CommandRuntimePostgresTest.connection
    post_holds = holds_fixture.HoldsPostgresTest.post_holds
    intent = holds_fixture.HoldsPostgresTest.intent

    def setUp(self):
        # Actual selected fixture's public synthetic profile and genesis; no
        # fake ScopeContext, auth override, ready-row shortcut or permission mock.
        holds_fixture.HoldsPostgresTest.setUp(self)
        self.api = importlib.import_module('packages.spine.api.app')
        self.assertNotIn(session.require_operator, self.app.dependency_overrides)
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) '
                          'VALUES(%s,%s)', (self.tenant, 'fictional-capture-oncall'))
        self._copy_seed_graph()

    def _copy_seed_graph(self):
        # Existing handoff_isolated_store_fixture's exact graph-copy convention.
        # Copy only the migration-seeded fictional campus, no invented ontology.
        for table in ('graph_releases', 'graph_nodes', 'graph_edges'):
            columns = [r[0] for r in self.conn.execute(
                "SELECT a.attname FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid "
                "WHERE c.relnamespace='spine'::regnamespace AND c.relname=%s AND a.attnum>0 "
                "AND NOT a.attisdropped AND a.attgenerated='' ORDER BY a.attnum", (table,))]
            self.assertIn('tenant_id', columns)
            names = ','.join('"'+c.replace('"', '""')+'"' for c in columns)
            selection = ','.join('%s::uuid' if c == 'tenant_id' else 'g."'+c.replace('"', '""')+'"' for c in columns)
            inserted = self.conn.execute('INSERT INTO spine.'+table+'('+names+') SELECT '+selection+
                ' FROM spine.'+table+' g WHERE tenant_id=%s', (self.tenant, db_util.TENANT))
            self.assertGreater(inserted.rowcount, 0, table)

    def _fold(self):
        out = fold_staging(self.conn, tenant_id=self.tenant)
        self.assertEqual(out['quarantined'], 0, out)
        return out

    def _root(self, kind, identity):
        result = inspect_source_coverage(self.conn, tenant_id=self.tenant)
        rows = [r for r in result['roots'] if (r['subject_kind'], r['subject_id']) == (kind, str(identity))]
        self.assertEqual(len(rows), 1, result)
        return rows[0]

    def _covered(self, kind, identity, duty='open'):
        self._fold()
        row = self._root(kind, identity)
        self.assertEqual(row['state'], 'sealed', row)
        self.assertTrue(row['source_transition_coverage_with_inherited_authority_ceiling'], row)
        self.assertEqual(row['duty_state'], duty, row)
        return row

    def _captures(self, kind, identity):
        # Stable capture columns, no dependency/source_fact representation.
        return self.conn.execute('SELECT revision,operation,before_state,after_state,page_id,payload '
            'FROM spine.page_source_captures WHERE tenant_id=%s AND subject_kind=%s AND subject_id=%s '
            'ORDER BY revision', (self.tenant, kind, identity)).fetchall()

    def _history_preserved(self, kind, identity, old):
        self.assertEqual(self._captures(kind, identity)[:len(old)], old)

    def _page(self, kind, identity):
        rows = self.conn.execute('SELECT page_id,card_id,acked_at FROM spine.pages WHERE tenant_id=%s '
            'AND subject_kind=%s AND subject_id=%s', (self.tenant, kind, identity)).fetchall()
        self.assertEqual(len(rows), 1, rows)
        return str(rows[0][0])

    def _ack(self, kind, identity):
        page = self._page(kind, identity)
        response = self.client.post('/api/console/pages/'+page+'/acknowledge', json={})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()['acknowledged_by'], self.handle)
        self.assertIsNotNone(self.conn.execute('SELECT acked_at FROM spine.pages WHERE tenant_id=%s '
            'AND page_id=%s', (self.tenant, page)).fetchone()[0])
        return page

    def _ordinary(self):
        # test_paging.PageLane's lawful old-card fixture, actual clock performer.
        card = str(self.conn.execute("INSERT INTO spine.cards(tenant_id,base,created_at) "
            "VALUES(%s,'received',now()-interval '300 minutes') RETURNING card_id", (self.tenant,)).fetchone()[0])
        sweep_stale(self.conn, tenant_id=self.tenant)
        rows = self.conn.execute("SELECT task_id FROM spine.escalation_tasks WHERE tenant_id=%s "
            "AND card_id=%s AND kind='card_waiting_received' AND resolved_at IS NULL", (self.tenant, card)).fetchall()
        self.assertEqual(len(rows), 1, rows)
        return card, str(rows[0][0])

    def _quarantine(self):
        # Genuine fold poison producer, not a convenient staging_quarantine INSERT.
        card = str(self.conn.execute("INSERT INTO spine.cards(tenant_id,base) VALUES(%s,'triaged') "
            'RETURNING card_id', (self.tenant,)).fetchone()[0])
        stage = str(self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) "
            "VALUES(%s,%s,'claim.ratified',%s) RETURNING staging_id",
            (self.tenant, card, json.dumps({'reason':'Fictional violet lantern poison; example.edu'}))).fetchone()[0])
        out = fold_staging(self.conn, tenant_id=self.tenant)
        self.assertEqual(out['quarantined'], 1, out)
        rows = self.conn.execute("SELECT quarantine_id,paged_at,reconciled_at FROM spine.staging_quarantine "
            "WHERE tenant_id=%s AND staging_row->>'staging_id'=%s", (self.tenant, stage)).fetchall()
        self.assertEqual(len(rows), 1, rows)
        self.assertIsNone(rows[0][1]); self.assertIsNone(rows[0][2])
        return str(rows[0][0]), stage

    def _high_need(self, reason):
        # Actual assess -> signed approval snapshot -> restore-reach derivation.
        # Existing helper deliberately inserts delivery at state/accept instant:
        # accepted_at is immutable and cannot be backdated after live dispatch.
        label = uuid4().hex
        release = 'capture-reach-'+label
        ontology = self.conn.execute("SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1").fetchone()[0]
        self.conn.execute("INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
            "VALUES(%s,'graph','fictional fixture',now(),'Fictional reach fixture')", (release,))
        self.conn.execute('INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) '
            "VALUES(%s,%s,%s,'{\"source\":\"synthetic fixture\",\"ingestion_run\":\"6030\"}')", (self.tenant, release, ontology))
        suffix = label
        self.conn.execute('INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance) '
            "VALUES(%s,%s,%s,%s,'space','Fictional Reach Hall','asserted_fact','{\"source_document\":\"fictional-plan.pdf\"}')",
            (self.tenant, release, ontology, 'space-rr-'+suffix))
        member = 'fictional-high-need-'+label
        with mock.patch.object(reach_fixture, 'RELEASE', release), \
             mock.patch.object(reach_fixture, 'NOW', datetime.now(timezone.utc)), \
             mock.patch.object(reach_fixture, 'APPROVER', self.handle):
            notice = reach_fixture.RestoreReach._notice(self, suffix, declared=[member], tenant=self.tenant)
            if reason == 'channel_failed':
                reach_fixture.RestoreReach._row(self, notice, member, 'sms', 'failed', tenant=self.tenant)
            elif reason == 'unreached_timeout':
                reach_fixture.RestoreReach._row(self, notice, member, 'email', 'dispatched', ago_minutes=61, tenant=self.tenant)
            elif reason == 'endpoint_suppressed':
                reach_fixture.RestoreReach._row(self, notice, member, 'email', 'endpoint_suppressed', detail='no_endpoint', tenant=self.tenant)
            else:
                raise AssertionError('closed fixture reason')
        opened = open_restore_reach_tasks(self.conn, tenant_id=self.tenant, notice_id=notice)
        self.assertEqual(len(opened), 1, opened)
        row = opened[0]
        self.assertIsNone(row['refused']); self.assertTrue(row['opened']); self.assertTrue(row['high_need'])
        self.assertEqual(row['reason'], reason)
        return notice, member, row['task_id']

    def _ratify(self):
        response = self.client.post('/api/console/emergency-handoff/artifacts', json={
            'request_id':str(uuid4()), 'replaces_artifact_id':None,
            'reason':'Fictional campus exercise.', 'owner_handle':self.handle,
            'contacts':[{'contact_ref':'fictional-safety-desk','endpoint':'555-0142'}],
            'template_id':'fictional_referral_v1', 'mode':'fake_auto'})
        self.assertEqual(response.status_code, 201, response.text)
        self._fold()
        return response.json()

    def _web(self, rendered=True):
        label = uuid4().hex.translate(str.maketrans('0123456789', 'ghijklmnop'))
        response = self.client.post('/api/reports', json={'content_text':'There is a fire near the fictional library '+label})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()['disposition'], 'admitted')
        self.assertTrue(response.json()['emergency_redirect'])
        report, card = response.json()['report_id'], response.json()['card_id']
        if rendered:
            callback = self.client.post('/api/reports/'+report+'/deflection-rendered')
            self.assertEqual(callback.status_code, 200, callback.text)
            self.assertTrue(callback.json()['sealed'])
        return report, card

    def _discover(self, card):
        # Actual finite discovery performer; isolates its one source transaction
        # from later sweep passes for the one-proof/dual-proof comparison.
        out = {'discovered':0}
        handoff._discover(self.conn, self.tenant, card, out)
        self.assertEqual(out['discovered'], 1, out)
        return str(self.conn.execute('SELECT episode_id FROM spine.emergency_handoffs WHERE tenant_id=%s '
            'AND card_id=%s', (self.tenant, card)).fetchone()[0])

    def _progress(self, episode):
        return self.conn.execute("SELECT staging_id,payload,folded FROM spine.event_staging WHERE tenant_id=%s "
            "AND literal='redirect.handoff_progress' AND payload->>'episode_id'=%s ORDER BY staging_seq", (self.tenant, episode)).fetchall()

    def _handoff_sweep(self):
        out = handoff.sweep(self.conn, tenant_id=self.tenant, fake=None, claimant='fictional-capture-worker')
        self.assertEqual(out['failures'], [], out)
        return out

    def _wait_db(self, sql, args, bound, message):
        # Prospective real DB-clock wait, never edits ratified times/deadlines.
        until = time.monotonic()+bound
        while not self.conn.execute(sql, args).fetchone()[0]:
            if time.monotonic() >= until:
                self.fail(message)
            time.sleep(0.1)

    def test_ordinary_birth_page_ack_fold_keeps_open_duty_and_old_capture(self):
        card, task = self._ordinary()
        before = self._captures('escalation_task', task)
        self.assertEqual([r[1] for r in before], ['source_born'])
        self.assertIsNone(before[0][4])
        self._covered('escalation_task', task)
        sweep_pages(self.conn, tenant_id=self.tenant, window_at=lambda _: 'after_hours')
        self._ack('escalation_task', task)
        self._covered('escalation_task', task)
        self._history_preserved('escalation_task', task, before)
        self.assertIsNone(self.conn.execute('SELECT resolved_at FROM spine.escalation_tasks WHERE tenant_id=%s AND task_id=%s', (self.tenant, task)).fetchone()[0])

    def test_real_fold_quarantine_page_mark_ack_fold_is_cardless_and_open(self):
        root, poison = self._quarantine()
        before = self._captures('fold_quarantine', root)
        self._covered('fold_quarantine', root)
        sweep_pages(self.conn, tenant_id=self.tenant, window_at=lambda _: 'after_hours')
        page = self._ack('fold_quarantine', root)
        mark, card = self.conn.execute('SELECT q.paged_at,p.card_id FROM spine.staging_quarantine q JOIN spine.pages p '
            'ON p.tenant_id=q.tenant_id AND p.subject_id=q.quarantine_id WHERE q.tenant_id=%s AND q.quarantine_id=%s', (self.tenant, root)).fetchone()
        self.assertIsNotNone(mark); self.assertIsNone(card)
        self._covered('fold_quarantine', root)
        self._history_preserved('fold_quarantine', root, before)
        wire = json.dumps(self._captures('fold_quarantine', root), default=str)
        self.assertNotIn('Fictional violet lantern poison', wire)
        self.assertIsNotNone(page)

    def test_high_need_three_real_reasons_page_ack_named_close_and_suppression(self):
        for reason in ('channel_failed', 'unreached_timeout', 'endpoint_suppressed'):
            with self.subTest(reason=reason):
                notice, member, task = self._high_need(reason)
                before = self._captures('restore_reach_high_need', task)
                self.assertEqual(before[0][3]['opened_reason'], reason)
                self._covered('restore_reach_high_need', task)
                sweep_pages(self.conn, tenant_id=self.tenant, window_at=lambda _: 'business_hours')
                self._ack('restore_reach_high_need', task)
                self._covered('restore_reach_high_need', task)
                response = self.client.post('/api/console/escalations/'+task+'/resolve', json={'reason':'Fictional coordinator reached the recipient.'})
                self.assertEqual(response.status_code, 200, response.text)
                self._covered('restore_reach_high_need', task, 'source_closed_claim')
                self.assertEqual(open_restore_reach_tasks(self.conn, tenant_id=self.tenant, notice_id=notice), [])
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.restore_reach_tasks WHERE tenant_id=%s AND notice_id=%s AND member_ref=%s', (self.tenant, notice, member)).fetchone()[0], 1)
                self._history_preserved('restore_reach_high_need', task, before)
                wire = json.dumps(self._captures('restore_reach_high_need', task), default=str)
                self.assertNotIn(member, wire); self.assertNotIn('member_ref', wire)
                self.assertNotIn('Fictional coordinator reached the recipient.', wire)

    def test_emergency_one_proof_birth_page_ack_fold_keeps_episode_open(self):
        self._ratify(); _, card = self._web(); self._fold()
        episode = self._discover(card)
        proofs = self._progress(episode)
        self.assertEqual([r[1]['operation'] for r in proofs], ['discovered'])
        before = self._captures('emergency_handoff', episode)
        self._covered('emergency_handoff', episode)
        self._handoff_sweep()  # real adapter_missing -> real page owed route
        self._ack('emergency_handoff', episode)
        self._covered('emergency_handoff', episode)
        self._history_preserved('emergency_handoff', episode, before)
        phase = self.conn.execute('SELECT phase FROM spine.emergency_handoffs WHERE tenant_id=%s AND episode_id=%s', (self.tenant, episode)).fetchone()[0]
        self.assertNotEqual(phase, 'human_confirmed')

    def _dual_proof_birth(self):
        self._ratify(); _, card = self._web()
        self._wait_db("SELECT clock_timestamp()>created_at+interval '60 seconds' FROM spine.event_staging "
            "WHERE tenant_id=%s AND card_id=%s AND literal='redirect.contact_attempted' AND payload->>'surface'='member_web'",
            (self.tenant, card), 70, 'real original callback deadline did not elapse')
        self._fold()
        episode = self._discover(card)
        rows = self._progress(episode)
        self.assertEqual([r[1]['operation'] for r in rows], ['discovered','deadline_missed'])
        self.assertEqual([r[1]['revision'] for r in rows], [1,2])
        return episode, card, rows

    def test_emergency_actual_dual_proof_birth_folds_every_required_proof(self):
        episode, card, proofs = self._dual_proof_birth()
        self._covered('emergency_handoff', episode)
        sealed = self.conn.execute("SELECT payload->>'operation' FROM spine.events WHERE tenant_id=%s AND card_id=%s "
            "AND literal='redirect.handoff_progress' ORDER BY seq", (self.tenant, card)).fetchall()
        self.assertEqual(sealed, [('discovered',), ('deadline_missed',)])
        self._handoff_sweep(); self._ack('emergency_handoff', episode)
        self._covered('emergency_handoff', episode)

    def test_emergency_earlier_primary_folded_without_seal_blocks_later_seals(self):
        episode, card, proofs = self._dual_proof_birth()
        primary, final = proofs
        # One fault only: original primary folded mark without its seal. The
        # original emergency guard explicitly permits false -> true folded.
        self.conn.execute('UPDATE spine.event_staging SET folded=true WHERE tenant_id=%s AND staging_id=%s', (self.tenant, primary[0]))
        self._fold()
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.events WHERE tenant_id=%s AND card_id=%s "
            "AND literal='redirect.handoff_progress' AND payload->>'revision'='1'", (self.tenant, card)).fetchone()[0], 0)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.events WHERE tenant_id=%s AND card_id=%s "
            "AND literal='redirect.handoff_progress' AND payload->>'revision'='2'", (self.tenant, card)).fetchone()[0], 1)
        root = self._root('emergency_handoff', episode)
        self.assertNotEqual(root['state'], 'sealed', root)
        self.assertFalse(root['source_transition_coverage_with_inherited_authority_ceiling'], root)

    def test_prepared_internal_close_actual_signed_api_lost_observation_and_replay(self):
        card, task = self._ordinary()
        self._covered('escalation_task', task)
        old = self._captures('escalation_task', task)
        intent = self.intent('stale-resolve', card, task_id=task)
        prepared = self.post_holds('prepare', intent)
        body = intent | {'command_id':prepared['command_id']}
        self.post_holds('execute', body)  # deliberately omit returned observation
        recovered = self.post_holds('recover', {'card_id':card})
        self.assertEqual(recovered['outcome'], 'committed')
        after = self._captures('escalation_task', task)
        self.assertEqual([r[1] for r in after], ['source_born','internal_closed'])
        for _ in range(2):
            self.assertEqual(self.post_holds('execute', body), recovered)
            self.assertEqual(self._captures('escalation_task', task), after)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.holds_command_task_effects_private '
            'WHERE tenant_id=%s AND command_id=%s AND task_id=%s', (self.tenant, prepared['command_id'], task)).fetchone()[0], 1)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.triage_command_events_private WHERE tenant_id=%s "
            "AND command_id=%s AND event_kind='committed' AND effect_kind='task' AND staging_id IS NULL", (self.tenant, prepared['command_id'])).fetchone()[0], 1)
        self._covered('escalation_task', task, 'source_closed_claim')
        self._history_preserved('escalation_task', task, old)
        self.assertEqual(after[-1][5]['authority']['state'], 'private_command_effect')
        self.assertEqual(after[-1][5]['authority']['operator_id'], self.operator)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
            "AND literal='stale.resolved'", (self.tenant,)).fetchone()[0], 0)

    def _commit_or_named_refusal(self, statement, args):
        """Only an actual source constraint/privilege refusal earns this arm.

        Setup always occurs outside this helper; syntax, undefined columns,
        missing tables, missing imports and arbitrary exceptions fail the test.
        """
        try:
            with self.conn.transaction():
                self.conn.execute(statement, args)
                self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
        except psycopg.Error as error:
            self.assertIn(error.sqlstate, ('23514', '42501'), error)
            return False
        return True

    def test_original_source_task_reference_substitution_cannot_earn_coverage(self):
        card, task = self._ordinary()
        _, other = self._ordinary()
        rows = self.conn.execute("SELECT staging_id,payload,folded FROM spine.event_staging WHERE tenant_id=%s "
            "AND card_id=%s AND literal='report.stale_escalated' AND payload->>'task_id'=%s", (self.tenant, card, task)).fetchall()
        self.assertEqual(len(rows), 1, rows)
        stage, original, folded = rows[0]
        self.assertFalse(folded)
        self.assertEqual(original['_actor'], {'type':'system_job','ref':'escalation.sweep'})
        self.assertEqual(self._root('escalation_task', task)['state'], 'pending')
        changed = original | {'task_id':other}  # exactly one changed semantic field
        committed = self._commit_or_named_refusal('UPDATE spine.event_staging SET payload=%s WHERE tenant_id=%s AND staging_id=%s',
            (json.dumps(changed), self.tenant, stage))
        if committed:
            self._fold()  # genuine fold gives the substituted body valid canonical bytes
            self.assertEqual(self.conn.execute("SELECT payload->>'task_id' FROM spine.events WHERE tenant_id=%s AND card_id=%s "
                "AND literal='report.stale_escalated'", (self.tenant, card)).fetchall(), [(other,)])
            root = self._root('escalation_task', task)
            self.assertNotEqual(root['state'], 'sealed', root)
            self.assertFalse(root['source_transition_coverage_with_inherited_authority_ceiling'], root)
        else:
            self.assertEqual(self.conn.execute('SELECT payload FROM spine.event_staging WHERE staging_id=%s', (stage,)).fetchone()[0], original)
            self._covered('escalation_task', task)

    def test_original_source_actor_substitution_cannot_earn_coverage(self):
        card, task = self._ordinary()
        stage, original = self.conn.execute("SELECT staging_id,payload FROM spine.event_staging WHERE tenant_id=%s "
            "AND card_id=%s AND literal='report.stale_escalated' AND payload->>'task_id'=%s", (self.tenant, card, task)).fetchone()
        self.assertEqual(original['_actor'], {'type':'system_job','ref':'escalation.sweep'})
        changed = original | {'_actor':{'type':'system_job','ref':'fictional-wrong-source'}}
        committed = self._commit_or_named_refusal('UPDATE spine.event_staging SET payload=%s WHERE tenant_id=%s AND staging_id=%s',
            (json.dumps(changed), self.tenant, stage))
        self._fold()
        root = self._root('escalation_task', task)
        if committed:
            self.assertEqual(self.conn.execute("SELECT actor_ref FROM spine.events WHERE tenant_id=%s AND card_id=%s "
                "AND literal='report.stale_escalated'", (self.tenant, card)).fetchall(), [('fictional-wrong-source',)])
            self.assertNotEqual(root['state'], 'sealed', root)
            self.assertFalse(root['source_transition_coverage_with_inherited_authority_ceiling'], root)
        else:
            self.assertEqual(self.conn.execute('SELECT payload FROM spine.event_staging WHERE staging_id=%s', (stage,)).fetchone()[0], original)
            self.assertEqual(root['state'], 'sealed', root)

    def test_quarantine_mark_without_actual_page_is_refused_or_incomplete(self):
        root, _ = self._quarantine()
        self._covered('fold_quarantine', root)
        old = self._captures('fold_quarantine', root)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.pages WHERE tenant_id=%s AND subject_id=%s', (self.tenant, root)).fetchone()[0], 0)
        committed = self._commit_or_named_refusal('UPDATE spine.staging_quarantine SET paged_at=clock_timestamp() '
            'WHERE tenant_id=%s AND quarantine_id=%s', (self.tenant, root))
        if committed:
            self._fold()
            result = self._root('fold_quarantine', root)
            self.assertNotEqual(result['state'], 'sealed', result)
            self.assertFalse(result['source_transition_coverage_with_inherited_authority_ceiling'], result)
        else:
            self.assertIsNone(self.conn.execute('SELECT paged_at FROM spine.staging_quarantine WHERE tenant_id=%s AND quarantine_id=%s', (self.tenant, root)).fetchone()[0])
            self.assertEqual(self._captures('fold_quarantine', root), old)
            # Complete real page+fact+mark transaction still must succeed.
            sweep_pages(self.conn, tenant_id=self.tenant, window_at=lambda _: 'after_hours')
            self._page('fold_quarantine', root)
            self._covered('fold_quarantine', root)

    def test_expired_signed_cookie_with_valid_scope_never_closes_prepared_task(self):
        card, task = self._ordinary()
        intent = self.intent('stale-resolve', card, task_id=task)
        prepared = self.post_holds('prepare', intent)
        body = intent | {'command_id':prepared['command_id']}
        who = self.client.get('/api/console/session/whoami')
        self.assertEqual(who.status_code, 200, who.text)
        expired = session.mint_token(self.operator, self.tenant,
            now=int(time.time())-session.SESSION_TTL_SECONDS-60)
        # A real domain-separated scope MAC over the real current identity and
        # this expired signed cookie. It is deliberately NOT authentication.
        proof = report_surface.operator_token(who.json(), expired)
        stranger = self.new_client()
        stranger.cookies.set(session.SESSION_COOKIE, expired)
        response = stranger.post('/api/console/holds-command/execute', json=body,
            headers={report_surface.HEADER:proof})
        self.assertEqual(response.status_code, 401, response.text)
        self.assertIsNone(self.conn.execute('SELECT resolved_at FROM spine.escalation_tasks WHERE tenant_id=%s AND task_id=%s', (self.tenant, task)).fetchone()[0])
        self.assertEqual([r[1] for r in self._captures('escalation_task', task)], ['source_born'])
        # Positive control uses the actual login cookie through the same API.
        self.assertEqual(self.post_holds('execute', body)['outcome'], 'committed')
        self._covered('escalation_task', task, 'source_closed_claim')

    def test_lawful_same_episode_earlier_callback_correction_and_reset_opposites(self):
        self._ratify(); report, card = self._web(rendered=False)
        with self.connection() as producer:
            with producer.transaction():
                early = producer.execute('SELECT transaction_timestamp()').fetchone()[0]
                episode = self._discover(card)
                initial = self.conn.execute('SELECT origin_basis,origin_at,first_due_at FROM spine.emergency_handoffs '
                    'WHERE tenant_id=%s AND episode_id=%s', (self.tenant, episode)).fetchone()
                self.assertEqual(initial[0], 'discovery_only'); self.assertIsNone(initial[2])
                self.assertLess(early, initial[1])
                @contextmanager
                def borrowed():
                    yield producer
                # Existing Origin fixture's actual callback writer in an earlier
                # transaction. This is a timing seam, NOT signed HTTP evidence.
                with mock.patch.object(self.api, '_conn', borrowed):
                    result = self.api.deflection_rendered(UUID(report))
                self.assertTrue(result.sealed)
            stage = self.conn.execute("SELECT staging_id,created_at FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
                "AND literal='redirect.contact_attempted' AND payload->>'surface'='member_web'", (self.tenant, card)).fetchone()
            self.assertEqual(stage[1], early)
        old = self._captures('emergency_handoff', episode)
        self._fold()
        out = {'origin_corrected':0,'deadline_missed':0}
        handoff._record(self.conn, self.tenant, episode, out)
        self.assertEqual(out['origin_corrected'], 1, out)
        now = self.conn.execute('SELECT episode_id,origin_basis,origin_at,first_due_at FROM spine.emergency_handoffs '
            'WHERE tenant_id=%s AND episode_id=%s', (self.tenant, episode)).fetchone()
        self.assertEqual(str(now[0]), episode); self.assertEqual(now[1], 'callback_stage')
        self.assertEqual(now[2], early); self.assertEqual((now[3]-early).total_seconds(), 60)
        self.assertIn('origin_corrected', [r[1] for r in self._captures('emergency_handoff', episode)])
        self._covered('emergency_handoff', episode)
        self._history_preserved('emergency_handoff', episode, old)
        before = self._captures('emergency_handoff', episode)
        for mutation in ("origin_at=origin_at+interval '1 second',first_due_at=first_due_at+interval '1 second'",
                         "origin_basis='discovery_only',first_due_at=NULL",
                         "transition_snapshot='{}'::jsonb"):
            with self.subTest(mutation=mutation), self.assertRaises(psycopg.errors.CheckViolation) as refused:
                with self.conn.transaction():
                    self.conn.execute('UPDATE spine.emergency_handoffs SET '+mutation+' WHERE tenant_id=%s AND episode_id=%s', (self.tenant, episode))
                    self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
            self.assertEqual(refused.exception.diag.constraint_name, 'eh_episode_immutable')
            self.assertEqual(self._captures('emergency_handoff', episode), before)

    def test_copied_emergency_progress_has_no_source_transition(self):
        self._ratify(); _, card = self._web(); self._fold()
        episode = self._discover(card)
        self.assertEqual(len(self._progress(episode)), 1)
        self._covered('emergency_handoff', episode)
        original = self._progress(episode)  # committed folded mark is part of this snapshot
        with self.assertRaises(psycopg.errors.CheckViolation) as refused:
            with self.conn.transaction():
                self.conn.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                    "VALUES(%s,%s,'redirect.handoff_progress',%s)", (self.tenant, card, json.dumps(original[0][1])))
                self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
        self.assertEqual(refused.exception.diag.constraint_name, 'eh_progress_binding')
        self.assertEqual(self._progress(episode), original)
        self._covered('emergency_handoff', episode)

    def test_handoff_unconfirmed_answer_is_not_revived_until_real_new_attempt(self):
        # No artifact: the actual source is manual_required/artifact_missing
        # with no owner, so its real authenticated claim is available. A valid
        # artifact would already name an active owner and correctly refuse it.
        _, card = self._web(); self._fold()
        episode = self._discover(card); self._handoff_sweep()
        response = self.client.post('/api/console/emergency-handoffs/'+episode+'/claim', json={
            'request_id':str(uuid4()),'reason':'Fictional operator assumes the manual task.'})
        self.assertEqual(response.status_code, 200, response.text)
        self._wait_db("SELECT clock_timestamp()>max(created_at)+interval '2 minutes' FROM spine.event_staging "
            "WHERE tenant_id=%s AND card_id=%s AND literal='redirect.handoff_progress' AND payload->>'operation'='owner_claimed'",
            (self.tenant, card), 130, 'real owner-claim cadence did not elapse')
        sweep_stale(self.conn, tenant_id=self.tenant)
        query = "SELECT task_id,resolved_at FROM spine.escalation_tasks WHERE tenant_id=%s AND card_id=%s AND kind='handoff_unconfirmed' ORDER BY opened_at"
        rows = self.conn.execute(query, (self.tenant, card)).fetchall()
        self.assertEqual(len(rows), 1, rows); self.assertIsNone(rows[0][1]); task = str(rows[0][0])
        self._covered('escalation_task', task)
        intent = self.intent('stale-resolve', card, task_id=task)
        prepared = self.post_holds('prepare', intent)
        result = self.post_holds('execute', intent | {'command_id':prepared['command_id']})
        self.assertEqual(result['outcome'], 'committed')
        self.post_holds('acknowledge', {'card_id':card,'command_id':prepared['command_id']})
        old = self._captures('escalation_task', task)
        sweep_stale(self.conn, tenant_id=self.tenant)
        self.assertEqual(len(self.conn.execute(query, (self.tenant, card)).fetchall()), 1)
        self._covered('escalation_task', task, 'source_closed_claim')
        # A genuine new human attempt, after the answered task, resets cadence
        # for a NEW task identity; no task reopening or timestamp rewrite.
        attempt = self.intent('contact-attempt', card)
        prepared2 = self.post_holds('prepare', attempt)
        self.assertEqual(self.post_holds('execute', attempt | {'command_id':prepared2['command_id']})['outcome'], 'committed')
        self._wait_db("SELECT clock_timestamp()>max(created_at)+interval '2 minutes' FROM spine.event_staging "
            "WHERE tenant_id=%s AND card_id=%s AND literal='redirect.contact_attempted' AND payload->>'variant'='human_recorded'",
            (self.tenant, card), 130, 'real new-attempt cadence did not elapse')
        sweep_stale(self.conn, tenant_id=self.tenant)
        later = self.conn.execute(query, (self.tenant, card)).fetchall()
        self.assertEqual(len(later), 2, later); self.assertNotEqual(later[1][0], later[0][0])
        self.assertIsNotNone(later[0][1]); self.assertIsNone(later[1][1])
        self._covered('escalation_task', str(later[1][0]))
        self._history_preserved('escalation_task', task, old)

    def test_page_ack_and_human_confirmation_leave_actual_uncertainty_recovery_open(self):
        from packages.spine.tests.test_governed_handoff import cutc_fake
        self._ratify(); _, card = self._web(); self._fold()
        _, fake = cutc_fake(self)
        actual_accept = fake.accept
        def accept_then_lose_observation(request, *, entry):
            actual_accept(request, entry=entry)
            raise RuntimeError('fictional accepted receipt observation lost')
        # Concrete existing fictional adapter and real performer; controlled
        # callback result loss is not a real network/process/physical failure.
        with mock.patch.object(fake, 'accept', side_effect=accept_then_lose_observation):
            out = handoff.sweep(self.conn, tenant_id=self.tenant, fake=fake, claimant='fictional-recovery-capture')
        self.assertEqual(len(out['failures']), 1, out)
        episode, pending = self.conn.execute('SELECT episode_id,recovery_pending FROM spine.emergency_handoffs '
            'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone()
        episode = str(episode); self.assertTrue(pending)
        self._wait_db('SELECT clock_timestamp()>first_due_at FROM spine.emergency_handoffs WHERE tenant_id=%s AND episode_id=%s',
            (self.tenant, episode), 70, 'real first-due time did not elapse')
        self._handoff_sweep()  # absent adapter cannot reconcile the retained receipt
        self._ack('emergency_handoff', episode)
        self._covered('emergency_handoff', episode, 'recovery_pending')
        intent = self.intent('handoff-confirm', card)
        prepared = self.post_holds('prepare', intent)
        self.assertEqual(self.post_holds('execute', intent | {'command_id':prepared['command_id']})['outcome'], 'committed')
        phase, pending = self.conn.execute('SELECT phase,recovery_pending FROM spine.emergency_handoffs WHERE tenant_id=%s AND episode_id=%s', (self.tenant, episode)).fetchone()
        self.assertEqual(phase, 'human_confirmed'); self.assertTrue(pending)
        self._covered('emergency_handoff', episode, 'recovery_pending')
        # The actual worker can later recover the real fake's durable receipt.
        old = self._captures('emergency_handoff', episode)
        out = handoff.sweep(self.conn, tenant_id=self.tenant, fake=fake, claimant='fictional-recovery-capture')
        self.assertEqual(out['failures'], [], out)
        self._covered('emergency_handoff', episode, 'human_confirmed_claim')
        self._history_preserved('emergency_handoff', episode, old)


    def _assert_semantic_reader_mutant(self, kind, root, operation, field, value):
        self._covered(kind, root)
        rows = self.conn.execute('SELECT staging_id,revision,payload FROM spine.page_source_captures '
            'WHERE tenant_id=%s AND subject_kind=%s AND subject_id=%s AND operation=%s ORDER BY revision',
            (self.tenant, kind, root, operation)).fetchall()
        self.assertTrue(rows, (kind, root, operation))
        stage, revision, original = rows[-1]
        self.assertIn(field, original)
        self.assertNotEqual(original[field], value)
        def change(payload):
            return payload | {field:value}
        change.root, change.revision = root, revision
        proxy = _SemanticReadConnection(self.conn, stage, change)
        results = inspect_source_coverage(proxy, tenant_id=self.tenant)
        row = next(r for r in results['roots'] if (r['subject_kind'],r['subject_id']) == (kind,root))
        self.assertNotEqual(row['state'], 'sealed', row)
        self.assertFalse(row['source_transition_coverage_with_inherited_authority_ceiling'], row)
        # Mutant never changes actual stored captures or canonical facts.
        self.assertEqual(self.conn.execute('SELECT payload FROM spine.page_source_captures WHERE staging_id=%s', (stage,)).fetchone()[0], original)
        self._covered(kind, root)

    def test_reader_rejects_wrong_before_state_with_valid_mutant_canonical_hash(self):
        _, task = self._ordinary()
        sweep_pages(self.conn, tenant_id=self.tenant, window_at=lambda _: 'after_hours')
        self._ack('escalation_task', task)
        self._assert_semantic_reader_mutant('escalation_task', task, 'page_acknowledged', 'before_state', {})

    def test_reader_rejects_wrong_page_id_with_valid_mutant_canonical_hash(self):
        _, task = self._ordinary()
        sweep_pages(self.conn, tenant_id=self.tenant, window_at=lambda _: 'after_hours')
        self._assert_semantic_reader_mutant('escalation_task', task, 'page_linked', 'page_id', str(uuid4()))

    def test_reader_rejects_wrong_cardless_scope_with_valid_mutant_canonical_hash(self):
        root, _ = self._quarantine()
        self._assert_semantic_reader_mutant('fold_quarantine', root, 'source_born', 'scope', 'tenant')
