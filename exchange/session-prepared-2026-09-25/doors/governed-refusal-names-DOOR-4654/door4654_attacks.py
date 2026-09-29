"""DOOR 4654 scratch probe. Lives outside every worktree; never added to a tree.

Reuses GovernedHandoffCutBStore's real fixture (own container via
SPINE_TEST_WORKER). Run ONLY the test_door_* selectors; the inherited witness
methods are not selected. Fictional data only (the fixture's own).
"""
import json
import psycopg
from uuid import uuid4

from packages.spine.tests import db_util
from packages.spine.tests.test_governed_handoff import (
    GovernedHandoffCutBStore, handoff_named, handoff_ratify, handoff_fold, handoff_web)


class Rollback(Exception):
    pass


class DoorAttack(GovernedHandoffCutBStore):

    def _named(self, sql, args=()):
        """Return (sqlstate, constraint_name) of the refusal, or None if it passed."""
        try:
            with self.conn.transaction():
                self.conn.execute(sql, args)
                self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
                raise Rollback
        except Rollback:
            return None
        except psycopg.Error as e:
            return (e.sqlstate, e.diag.constraint_name)

    def _pred_seq(self, card):
        return self.conn.execute("SELECT seq FROM spine.events WHERE tenant_id=%s AND card_id=%s "
            "AND literal='redirect.contact_attempted' ORDER BY seq", (db_util.TENANT, card)).fetchall()

    # (a1) waiting_proof(awaiting_fold, predecessor NULL) -> queued binds predecessor_seq
    def test_door_a1_authority_bound_binds_seq_from_null(self):
        handoff_ratify(self); handoff_fold(self)
        report, card = handoff_web(self)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            episode = str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) '
                'VALUES(%s,%s) RETURNING episode_id', (db_util.TENANT, card)).fetchone()[0])
        waiting = self._row('emergency_handoffs', 'episode_id', episode)
        print('A1_BEFORE', json.dumps({k: waiting[k] for k in ('phase', 'manual_reason', 'predecessor_seq')}))
        self.assertEqual(waiting['phase'], 'waiting_proof')
        self.assertIsNone(waiting['predecessor_seq'])
        handoff_fold(self)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='queued',manual_reason=NULL "
                "WHERE tenant_id=%s AND episode_id=%s", (db_util.TENANT, episode))
        after = self._row('emergency_handoffs', 'episode_id', episode)
        seqs = self._pred_seq(card)
        print('A1_AFTER', json.dumps({'phase': after['phase'], 'predecessor_seq': after['predecessor_seq'],
            'predecessor.seq': after['predecessor'] and after['predecessor'].get('seq'),
            'events_seq': [s[0] for s in seqs], 'last_op': self._facts(episode)[-1]['operation']}))
        self.assertEqual(after['phase'], 'queued')
        self.assertIsNotNone(after['predecessor_seq'])
        self.assertEqual(after['predecessor_seq'], seqs[0][0])
        self.assertEqual(self._facts(episode)[-1]['operation'], 'authority_bound')

    # (a2) waiting_proof WITH a filled predecessor_seq (artifact proof pending) -> queued
    def test_door_a2_authority_bound_with_filled_seq(self):
        report, card = handoff_web(self)
        handoff_fold(self)
        handoff_ratify(self)          # ratified after the fold: proof not yet sealed
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            episode = str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) '
                'VALUES(%s,%s) RETURNING episode_id', (db_util.TENANT, card)).fetchone()[0])
        waiting = self._row('emergency_handoffs', 'episode_id', episode)
        print('A2_BEFORE', json.dumps({k: waiting[k] for k in ('phase', 'manual_reason', 'predecessor_seq')}))
        self.assertEqual(waiting['phase'], 'waiting_proof')
        self.assertIsNotNone(waiting['predecessor_seq'])
        handoff_fold(self)            # seals the artifact proof
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='queued',manual_reason=NULL "
                "WHERE tenant_id=%s AND episode_id=%s", (db_util.TENANT, episode))
        after = self._row('emergency_handoffs', 'episode_id', episode)
        print('A2_AFTER', json.dumps({'phase': after['phase'], 'predecessor_seq': after['predecessor_seq'],
            'last_op': self._facts(episode)[-1]['operation']}))
        self.assertEqual(after['phase'], 'queued')
        self.assertEqual(after['predecessor_seq'], waiting['predecessor_seq'])
        self.assertEqual(self._facts(episode)[-1]['operation'], 'authority_bound')
        # and the filled value is now immutable through a direct write
        got = self._named('UPDATE spine.emergency_handoffs SET predecessor_seq=predecessor_seq+1 '
            'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
        print('A2_DIRECT_SEQ_WRITE', got)
        self.assertEqual(got, ('23514', 'eh_episode_immutable'))
        got = self._named('UPDATE spine.emergency_handoffs SET predecessor_seq=NULL '
            'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
        print('A2_DIRECT_SEQ_NULL', got)
        self.assertEqual(got, ('23514', 'eh_episode_immutable'))

    # (b) same-values UPDATEs of an attempt row are not refused, replica or not
    def test_door_b_noop_attempt_update_not_refused(self):
        episode, card, attempt, claim, permit = self._prepared_claim()
        before = self._row('emergency_handoff_attempts', 'attempt_id', attempt)
        facts = len(self._facts(episode))
        for replica in (True, False):
            for assignment in ('episode_id=episode_id', 'lookup_observations=lookup_observations',
                               'status=status', 'tenant_id=tenant_id'):
                with self.subTest(replica=replica, assignment=assignment):
                    with self.conn.transaction():
                        if replica:
                            self.conn.execute('SET LOCAL session_replication_role=replica')
                        n = self.conn.execute('UPDATE spine.emergency_handoff_attempts SET ' + assignment +
                            ' WHERE tenant_id=%s AND attempt_id=%s', (db_util.TENANT, attempt)).rowcount
                    print('B_NOOP', replica, assignment, 'rowcount', n)
                    self.assertEqual(n, 1)
        self.assertEqual(self._row('emergency_handoff_attempts', 'attempt_id', attempt), before)
        self.assertEqual(len(self._facts(episode)), facts)

    # (c) episode_id moved to an EXISTING other episode, and other identity moves
    def test_door_c_identity_moves_are_immutable(self):
        episode, card, attempt, claim, permit = self._prepared_claim()
        _, second_card = handoff_web(self); handoff_fold(self)
        other = str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) '
            'VALUES(%s,%s) RETURNING episode_id', (db_util.TENANT, second_card)).fetchone()[0])
        self.assertNotEqual(other, episode)
        before = self._row('emergency_handoff_attempts', 'attempt_id', attempt)
        cases = [('episode_id=%s', other), ('episode_id=%s', str(uuid4())), ('contact_index=1', None),
                 ("request_sha256=repeat('0',64)", None), ('attempt_id=%s', str(uuid4())),
                 ('expected_store_uuid=%s', str(uuid4()))]
        for replica in (True, False):
            for assignment, param in cases:
                with self.subTest(replica=replica, assignment=assignment, param=param):
                    args = ([param] if param is not None else []) + [db_util.TENANT, attempt]
                    try:
                        with self.conn.transaction():
                            if replica:
                                self.conn.execute('SET LOCAL session_replication_role=replica')
                            self.conn.execute('UPDATE spine.emergency_handoff_attempts SET ' + assignment +
                                ' WHERE tenant_id=%s AND attempt_id=%s', args)
                            raise Rollback
                    except Rollback:
                        got = None
                    except psycopg.Error as e:
                        got = (e.sqlstate, e.diag.constraint_name)
                    print('C_MOVE', replica, assignment, 'existing-other' if param == other else '', got)
                    self.assertEqual(got, ('23514', 'eh_attempt_immutable'))
        self.assertEqual(self._row('emergency_handoff_attempts', 'attempt_id', attempt), before)

    # (d) staging guard names: progress rows vs other guarded literals; not widened; fold lawful
    def test_door_d_staging_guard_names(self):
        episode, card, report, artifact = self._new_episode()
        T = db_util.TENANT
        rows = self.conn.execute("SELECT literal,folded,count(*) FROM spine.event_staging WHERE tenant_id=%s "
            "GROUP BY 1,2 ORDER BY 1,2", (T,)).fetchall()
        print('D_ROWS', rows)
        prog = "literal='redirect.handoff_progress' AND payload->>'episode_id'=%s"
        checks = [
            ('DELETE progress', "DELETE FROM spine.event_staging WHERE tenant_id=%s AND " + prog, (T, episode), 'eh_progress_binding'),
            ('DELETE artifact_ratified', "DELETE FROM spine.event_staging WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified'", (T,), 'eh_proof_immutable'),
            ('UPDATE artifact_ratified payload', "UPDATE spine.event_staging SET payload=payload||'{\"reason\":\"x\"}' WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified'", (T,), 'eh_proof_immutable'),
            ('UPDATE artifact_ratified folded->false', "UPDATE spine.event_staging SET folded=false WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified' AND folded", (T,), 'eh_proof_immutable'),
            ('UPDATE progress payload', "UPDATE spine.event_staging SET payload=jsonb_set(payload,'{revision}','999') WHERE tenant_id=%s AND " + prog, (T, episode), 'eh_progress_binding'),
            ('UPDATE progress literal->contact_attempted', "UPDATE spine.event_staging SET literal='redirect.contact_attempted' WHERE tenant_id=%s AND " + prog, (T, episode), 'eh_progress_binding'),
            ('UPDATE artifact_ratified literal->progress', "UPDATE spine.event_staging SET literal='redirect.handoff_progress' WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified'", (T,), 'eh_progress_binding'),
            ('TRUNCATE', 'TRUNCATE spine.event_staging', (), 'eh_proof_immutable'),
        ]
        for label, sql, args, want in checks:
            with self.subTest(label=label):
                got = self._named(sql, args)
                print('D_CHECK', label, got)
                self.assertEqual(got, ('23514', want))
        # not widened: an UNGUARDED row (the member-web contact_attempted, no governed schema) deletes freely
        unguarded = "literal='redirect.contact_attempted' AND card_id=%s AND payload->>'surface'='member_web'"
        n = self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND ' + unguarded, (T, card)).fetchone()[0]
        self.assertEqual(n, 1)
        got = self._named('DELETE FROM spine.event_staging WHERE tenant_id=%s AND ' + unguarded, (T, card))
        print('D_UNGUARDED_DELETE', got)
        self.assertIsNone(got)
        # fold stays lawful: the episode's unfolded progress rows fold without refusal
        unfolded = self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND NOT folded AND ' + prog, (T, episode)).fetchone()[0]
        handoff_fold(self)
        still = self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND NOT folded AND ' + prog, (T, episode)).fetchone()[0]
        print('D_FOLD', 'unfolded_before', unfolded, 'unfolded_after', still)
        self.assertGreater(unfolded, 0)
        self.assertEqual(still, 0)
        # and a folded progress row cannot be unfolded
        got = self._named('UPDATE spine.event_staging SET folded=false WHERE tenant_id=%s AND ' + prog, (T, episode))
        print('D_UNFOLD_PROGRESS', got)
        self.assertEqual(got, ('23514', 'eh_progress_binding'))

    # (a3) caller-supplied predecessor_seq inside the lawful waiting_proof->queued UPDATE
    def test_door_a3_caller_supplied_seq_in_authority_bound(self):
        report, card = handoff_web(self)
        handoff_fold(self)
        handoff_ratify(self)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            episode = str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) '
                'VALUES(%s,%s) RETURNING episode_id', (db_util.TENANT, card)).fetchone()[0])
        waiting = self._row('emergency_handoffs', 'episode_id', episode)
        self.assertEqual(waiting['phase'], 'waiting_proof')
        self.assertIsNotNone(waiting['predecessor_seq'])
        handoff_fold(self)
        got = self._named("UPDATE spine.emergency_handoffs SET phase='queued',manual_reason=NULL,"
            "predecessor_seq=predecessor_seq+1000 WHERE tenant_id=%s AND episode_id=%s", (db_util.TENANT, episode))
        print('A3_CALLER_SEQ', got)
        after = self._row('emergency_handoffs', 'episode_id', episode)
        print('A3_ROW', after['phase'], after['predecessor_seq'])
