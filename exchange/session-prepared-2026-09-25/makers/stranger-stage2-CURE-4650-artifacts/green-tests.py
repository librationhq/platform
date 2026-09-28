"""Finite Stage2 models only; no backend, acquisition, Docker or real replay."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools import stranger_ceremony as ceremony

# Independent tiny ledger and command inventory, not an implementation factory.
STORY = 'tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG'
OTHER = 'tests/test_console_holds.py::Holds::test_THE_LOOP_CLOSES'
LEDGER = ("A fictional scope qualification remains.\n\n"
          "| id | class | capability | mechanism | witness | floor | evidence | state |\n"
          "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
          f"| J1 | journey | bounded story | fixture | {STORY} | UNMEASURED | partial | AMBER |\n"
          f"| MIX | refusal | mixed | fixture | {STORY}; {OTHER} | UNMEASURED | unavailable | RED |\n\n"
          "Published CLI platform qualification remains.\n")
SOURCE = {'commit': 'a' * 40, 'tree': 'b' * 40, 'bindings': {'fixture.py': 'c' * 64}}
STAGES = ['acquire', 'dependencies', 'web-test', 'web-build', 'console-guards',
          'oracle', 'oracle-closure', 'replay', 'revalidate', 'ledger-snapshot', 'finalize']


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                    ensure_ascii=False).encode()).hexdigest()


def sealed(value):
    return {'data': value, 'sha256': digest(value)}


class CeremonyModels(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'raw').mkdir()
        (self.root / 'derivative').mkdir()
        (self.root / 'raw/operation.txt').write_bytes(b'fictional /private/run path\n')
        (self.root / 'derivative/operation.txt').write_bytes(b'fictional <run> path\n')
        self.snapshot = ceremony.ledger_snapshot(LEDGER)

    def model(self):
        # Test-local adapter constructs observations; production has no adapter.
        run = 'fictional-attempt-one'
        chain = digest(SOURCE)
        records = []
        for index, name in enumerate(STAGES):
            record = sealed({'index': index, 'id': name, 'run_id': run,
                             'source': digest(SOURCE), 'input': chain,
                             'plan': ceremony.command_plan()[index],
                             'exit': 0, 'kind': 'simulated'})
            records.append(record)
            chain = record['sha256']
        claims = []
        for row in self.snapshot['rows']:
            witnesses = []
            for selector in row['selectors']:
                witnesses.append({'selector': selector,
                                  'disposition': 'simulated_story_observation' if selector == STORY
                                  else 'unavailable_in_this_replay'})
            claims.append({'row': copy.deepcopy(row), 'witnesses': witnesses, 'reproduced': False})
        original = (self.root / 'raw/operation.txt').read_bytes()
        derivative = (self.root / 'derivative/operation.txt').read_bytes()
        files = [{'path': 'operation.txt', 'category': 'operational',
                  'bytes': len(original), 'sha256': hashlib.sha256(original).hexdigest()}]
        frozen = sealed({'run_id': run, 'source': digest(SOURCE), 'files': files})
        return {'schema': 1, 'mode': 'simulated', 'run_id': run, 'source': SOURCE,
                'finalized': True, 'stages': records, 'ledger': sealed(copy.deepcopy(self.snapshot)),
                'claims': sealed(claims),
                'resources': sealed({'kind': 'simulated', 'run_id': run, 'source': digest(SOURCE),
                                     'continuous': True, 'endpoint': 'fictional-endpoint',
                                     'objects': [{'id': 'fictional-child-start1', 'kind': 'process',
                                                  'owned': True, 'absent': True}], 'errors': []}),
                'copy': {'payload': frozen, 'receipt': sealed({'run_id': run, 'source': digest(SOURCE),
                         'payload': frozen['sha256'], 'acknowledged': True, 'kind': 'simulated'}),
                         'derivatives': [{'path': 'operation.txt', 'original': files[0],
                                          'bytes': len(derivative), 'sha256': hashlib.sha256(derivative).hexdigest(),
                                          'transform': 'redact-paths-v1', 'omission_reason': None}],
                         'original_stage1_revalidation_from_this_copy': False},
                'stage1': {'ceremony_complete': False, 'resource_cleanup': 'unmeasured'},
                'ceremony_complete': False, 'readiness_claimed': False}

    def verify(self, model):
        return ceremony.verify_report(model, expected_source=SOURCE, ledger_text=LEDGER,
                                      payload_root=self.root)

    def reseal_stages(self, model):
        chain = digest(model['source'])
        for record in model['stages']:
            record['data']['input'] = chain
            record['sha256'] = digest(record['data'])
            chain = record['sha256']

    def test_lawful_model_accounts_partial_rows_but_cannot_complete(self):
        result = self.verify(self.model())
        self.assertTrue(result['model_valid'], result)
        self.assertTrue(result['claims_accounted_for'])
        self.assertFalse(result['ceremony_complete'])
        self.assertFalse(result['normal_run_closure'])
        self.assertFalse(result['readiness_claimed'])
        self.assertEqual(result['source_counts'], {'rows': 2, 'selectors': 2, 'story': 1, 'nonstory': 1})

    def test_rehashed_source_stage_and_summary_lies_refuse(self):
        mutations = {
            'source': lambda m: m['source'].update(tree='d'*40),
            'missing': lambda m: m['stages'].pop(4),
            'duplicate-oracle': lambda m: m['stages'].insert(6, copy.deepcopy(m['stages'][5])),
            'duplicate-replay': lambda m: m['stages'].append(copy.deepcopy(m['stages'][7])),
            'reorder': lambda m: m['stages'].reverse(),
            'failed-prereq': lambda m: m['stages'][1]['data'].update(exit=9),
            'unknown-exit': lambda m: m['stages'][1]['data'].update(exit=None),
            'capture': lambda m: m['stages'][5]['data']['plan'].update(capture='enabled'),
            'partial-shards': lambda m: m['stages'][5]['data']['plan'].update(shards=1),
            'borrowed-run': lambda m: m['stages'][7]['data'].update(run_id='another-attempt'),
            'unfinalized': lambda m: m.update(finalized=False),
            'summary': lambda m: m.update(ceremony_complete=True),
            'readiness': lambda m: m.update(readiness_claimed=True),
            'real-label': lambda m: m.update(mode='measured'),
            'stage1-promotion': lambda m: m['stage1'].update(ceremony_complete=True),
        }
        for name, mutate in mutations.items():
            with self.subTest(name=name):
                m = self.model(); mutate(m); self.reseal_stages(m)
                self.assertFalse(self.verify(m)['model_valid'])

    def test_rehashed_claim_losses_states_and_aggregate_promotion_refuse(self):
        for kind in ('missing', 'duplicate', 'state', 'nonstory', 'promote', 'residue'):
            with self.subTest(kind=kind):
                m = self.model(); rows = m['claims']['data']
                if kind == 'missing': rows.pop()
                if kind == 'duplicate': rows.append(copy.deepcopy(rows[0]))
                if kind == 'state': rows[1]['row']['state'] = 'GREEN'
                if kind == 'nonstory': rows[1]['witnesses'][1]['disposition'] = 'aggregate_oracle_green'
                if kind == 'promote': rows[1]['reproduced'] = True
                if kind == 'residue': m['ledger']['data']['source_text'] = 'qualification erased'
                m['claims'] = sealed(rows); m['ledger'] = sealed(m['ledger']['data'])
                self.assertFalse(self.verify(m)['model_valid'])

    def test_unknown_resource_observation_and_imported_closure_refuse(self):
        for kind in ('real', 'loss', 'foreign', 'survivor', 'unknown', 'identity', 'cleanup'):
            with self.subTest(kind=kind):
                m = self.model(); r = m['resources']['data']
                if kind == 'real': r['kind'] = 'measured'
                if kind == 'loss': r['continuous'] = False
                if kind == 'foreign': r['objects'][0]['owned'] = False
                if kind == 'survivor': r['objects'][0]['absent'] = False
                if kind == 'unknown': r['objects'][0]['absent'] = None
                if kind == 'identity': r['objects'].append(copy.deepcopy(r['objects'][0]))
                if kind == 'cleanup': r['errors'] = ['fictional cleanup failure']
                m['resources'] = sealed(r)
                self.assertFalse(self.verify(m)['model_valid'])

    def test_copy_corruptions_refuse_even_with_rehashed_receipts(self):
        for kind in ('crossrun', 'noack', 'circular', 'derivative-original', 'ca-transform', 'omit', 'stage1'):
            with self.subTest(kind=kind):
                m = self.model(); c = m['copy']
                if kind == 'crossrun': c['receipt']['data']['run_id'] = 'another-attempt'
                if kind == 'noack': c['receipt']['data']['acknowledged'] = False
                if kind == 'circular': c['payload']['data']['files'][0]['path'] = 'receipt.json'
                if kind == 'derivative-original': c['payload']['data']['files'][0].update(bytes=21, sha256=c['derivatives'][0]['sha256'])
                if kind == 'ca-transform':
                    c['payload']['data']['files'][0]['category'] = 'public_ca'
                    c['derivatives'][0]['original'] = copy.deepcopy(c['payload']['data']['files'][0])
                if kind == 'omit': c['derivatives'][0].update(sha256=None, bytes=None)
                if kind == 'stage1': c['original_stage1_revalidation_from_this_copy'] = True
                c['payload'] = sealed(c['payload']['data'])
                c['receipt']['data']['payload'] = c['payload']['sha256']
                c['receipt'] = sealed(c['receipt']['data'])
                self.assertFalse(self.verify(m)['model_valid'])
        m = self.model(); (self.root / 'raw/operation.txt').write_bytes(b'truncated')
        self.assertFalse(self.verify(m)['model_valid'])

    def test_coexisting_failures_preserve_stage_exit_and_do_not_overwrite(self):
        m = self.model(); m['stages'][1]['data']['exit'] = 17; self.reseal_stages(m)
        m['resources']['data']['errors'] = ['cleanup failed']
        m['resources'] = sealed(m['resources']['data'])
        m['copy']['receipt']['data']['acknowledged'] = False
        m['copy']['receipt'] = sealed(m['copy']['receipt']['data'])
        r = self.verify(m)
        self.assertIn(17, r['stage_exits'])
        self.assertTrue(any('stages:' in x for x in r['refusals']))
        self.assertTrue(any('resources:' in x for x in r['refusals']))
        self.assertTrue(any('copy:' in x for x in r['refusals']))
        path = self.root / 'result.json'; ceremony.write_report(path, r)
        before = path.read_bytes()
        with self.assertRaises(FileExistsError): ceremony.write_report(path, {'ceremony_complete': True})
        self.assertEqual(path.read_bytes(), before)

    def test_production_run_refuses_before_acquisition_and_verifier_cannot_promote(self):
        tool = str(Path(ceremony.__file__))
        output = self.root / 'refusal.json'
        p = subprocess.run([sys.executable, tool, 'run', '--output', str(output)], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2, p.stderr)
        r = json.loads(output.read_text())
        self.assertEqual(r['attempted_stages'], [])
        self.assertFalse(r['ceremony_complete'])
        self.assertEqual(r['reason'], 'unsupported resource backend')
        self.assertEqual(set(self.root.iterdir()), {self.root/'raw', self.root/'derivative', output})

    def test_canonical_source_snapshot_counts_are_derived_and_residue_retained(self):
        text = (ceremony.ROOT / 'exchange/CAPABILITY_LEDGER.md').read_text()
        snap = ceremony.ledger_snapshot(text)
        self.assertEqual(snap['source_text'], text)
        self.assertGreater(len(snap['rows']), 100)
        self.assertEqual(set(snap['rows'][0]) - {'line', 'selectors'},
                         {'id', 'class', 'capability', 'mechanism', 'witness', 'floor', 'evidence', 'state'})

    def test_path_unknown_and_truncated_records_fail_closed(self):
        for path in ('../outside.txt', '/absolute.txt', 'a/../operation.txt', 'a//operation.txt'):
            with self.subTest(path=path):
                m = self.model(); c = m['copy']
                c['payload']['data']['files'][0]['path'] = path
                c['derivatives'][0]['path'] = path
                c['derivatives'][0]['original'] = copy.deepcopy(c['payload']['data']['files'][0])
                c['payload'] = sealed(c['payload']['data'])
                c['receipt']['data']['payload'] = c['payload']['sha256']
                c['receipt'] = sealed(c['receipt']['data'])
                self.assertFalse(self.verify(m)['model_valid'])
        for bad in (None, [], {}, {'schema': 1}):
            with self.subTest(shape=bad):
                r = self.verify(bad)
                self.assertFalse(r['model_valid'])
                self.assertFalse(r['ceremony_complete'])
        m = self.model(); m['copy']['receipt']['data']['acknowledged'] = 1
        m['copy']['receipt'] = sealed(m['copy']['receipt']['data'])
        self.assertFalse(self.verify(m)['model_valid'])
        target = self.root / 'raw/operation.txt'
        target.unlink(); target.symlink_to(self.root / 'derivative/operation.txt')
        self.assertFalse(self.verify(self.model())['model_valid'])

    def test_pr56_exact_json_types_and_adjacent_equalities(self):
        cases = [
            ('index-bool', 'stage', 0, 'index', False),
            ('index-float', 'stage', 0, 'index', 0.0),
            ('stage1-int', 'stage1', None, 'ceremony_complete', 0),
            ('stage1-float', 'stage1', None, 'ceremony_complete', 0.0),
            ('metadata-int', 'plan', 0, 'original_metadata', 1),
            ('alternates-int', 'plan', 0, 'alternates', 0),
            ('filters-int', 'plan', 0, 'filters', 0),
            ('gitlinks-int', 'plan', 0, 'gitlinks', 0),
            ('shared-int', 'plan', 1, 'shared_dependencies', 0),
            ('shards-float', 'plan', 5, 'shards', 6.0),
            ('ledger-line-float', 'ledger', None, 'line', None),
            ('claim-line-float', 'claim', None, 'line', None),
            ('original-length-float', 'original', None, 'bytes', None),
        ]
        for name, section, index, key, value in cases:
            with self.subTest(case=name):
                m = self.model()
                if section == 'stage': m['stages'][index]['data'][key] = value
                elif section == 'stage1': m['stage1'][key] = value
                elif section == 'plan': m['stages'][index]['data']['plan'][key] = value
                elif section == 'ledger':
                    row = m['ledger']['data']['rows'][0]; row[key] = float(row[key])
                elif section == 'claim':
                    row = m['claims']['data'][0]['row']; row[key] = float(row[key])
                else:
                    row = copy.deepcopy(m['copy']['derivatives'][0]['original']); row[key] = float(row[key])
                    m['copy']['derivatives'][0]['original'] = row
                self.reseal_stages(m)
                m['ledger'] = sealed(m['ledger']['data']); m['claims'] = sealed(m['claims']['data'])
                result = self.verify(m)
                print('PR56_TYPE', name, json.dumps(result), flush=True)
                self.assertFalse(result['model_valid'], name)

    def test_pr56_existing_strict_type_neighbors_remain_refused(self):
        cases = ('schema', 'exit', 'finalized', 'reproduced', 'continuous', 'owned',
                 'absent', 'acknowledged', 'raw-bytes', 'derivative-bytes')
        for name in cases:
            with self.subTest(case=name):
                m = self.model()
                if name == 'schema': m['schema'] = True
                elif name == 'exit': m['stages'][0]['data']['exit'] = False
                elif name == 'finalized': m['finalized'] = 1
                elif name == 'reproduced': m['claims']['data'][0]['reproduced'] = 0
                elif name == 'continuous': m['resources']['data']['continuous'] = 1
                elif name in ('owned', 'absent'): m['resources']['data']['objects'][0][name] = 1
                elif name == 'acknowledged': m['copy']['receipt']['data']['acknowledged'] = 1
                elif name == 'raw-bytes':
                    row = m['copy']['payload']['data']['files'][0]; row['bytes'] = float(row['bytes'])
                else:
                    row = m['copy']['derivatives'][0]; row['bytes'] = float(row['bytes'])
                self.reseal_stages(m)
                for key in ('claims', 'resources'): m[key] = sealed(m[key]['data'])
                m['copy']['payload'] = sealed(m['copy']['payload']['data'])
                m['copy']['receipt']['data']['payload'] = m['copy']['payload']['sha256']
                m['copy']['receipt'] = sealed(m['copy']['receipt']['data'])
                result = self.verify(m)
                print('PR56_EXISTING', name, json.dumps(result), flush=True)
                self.assertFalse(result['model_valid'], name)

    def test_pr56_declared_anchor_symlink_refuses(self):
        m = self.model(); anchor = self.root / 'anchor-link'
        anchor.symlink_to(self.root, target_is_directory=True)
        result = ceremony.verify_report(m, expected_source=SOURCE, ledger_text=LEDGER,
                                        payload_root=anchor)
        print('PR56_ANCHOR', json.dumps(result), flush=True)
        self.assertFalse(result['model_valid'])
        self.assertTrue(any('copy:' in r for r in result['refusals']))

    def test_pr56_arbitrary_operational_bytes_are_explicitly_unverified(self):
        m = self.model(); replacement = b'unrelated fictional replacement meaning\n'
        (self.root / 'derivative/operation.txt').write_bytes(replacement)
        m['copy']['derivatives'][0].update(bytes=len(replacement),
                                          sha256=hashlib.sha256(replacement).hexdigest())
        result = self.verify(m)
        print('PR56_TRANSFORM', json.dumps(result), flush=True)
        self.assertTrue(result['model_valid'], result)
        self.assertIs(result.get('operational_redactions_verified'), False)
        self.assertEqual(result.get('unverified_operational_transforms'),
                         [{'path': 'operation.txt', 'transform': 'redact-paths-v1'}])
        self.assertFalse(result['ceremony_complete'])

    def test_pr56_identity_public_artifacts_and_lawful_model_preserved(self):
        self.assertTrue(self.verify(self.model())['model_valid'])
        for category in ('operational', 'public_export', 'public_ca', 'public_proof'):
            with self.subTest(category=category):
                m = self.model(); raw = (self.root / 'raw/operation.txt').read_bytes()
                (self.root / 'derivative/operation.txt').write_bytes(raw)
                original = m['copy']['payload']['data']['files'][0]
                original['category'] = category
                m['copy']['payload'] = sealed(m['copy']['payload']['data'])
                m['copy']['receipt']['data']['payload'] = m['copy']['payload']['sha256']
                m['copy']['receipt'] = sealed(m['copy']['receipt']['data'])
                d = m['copy']['derivatives'][0]
                d.update(original=copy.deepcopy(original), transform='identity',
                         bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
                result = self.verify(m)
                self.assertTrue(result['model_valid'], result)
                changed = b'changed fictional identity bytes'
                (self.root / 'derivative/operation.txt').write_bytes(changed)
                d.update(bytes=len(changed), sha256=hashlib.sha256(changed).hexdigest())
                self.assertFalse(self.verify(m)['model_valid'])
