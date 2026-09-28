#!/usr/bin/env python3
"""Finite Stage2 bookkeeping models. Every real ceremony is unsupported.

No acquisition, installer, measured stage, resource observer or archive backend
is implemented here. Model integrity is not execution provenance/authenticity.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class Refused(ValueError):
    pass


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False).encode('utf-8')


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def command_plan():
    """Declarative future sequence only; none of these commands is executed."""
    return [
        {'id': 'acquire', 'operation': 'private local-object transfer',
         'original_metadata': True, 'alternates': False, 'filters': False,
         'gitlinks': False, 'destination': 'new private repository'},
        {'id': 'dependencies', 'operation': 'private source-declared install',
         'python': 'packages/spine/pyproject.toml dependencies and test extra',
         'node': ['npm', '--prefix', 'web', 'ci'], 'lock': 'web/package-lock.json',
         'shared_dependencies': False},
        {'id': 'web-test', 'argv': ['npm', '--prefix', 'web', 'test']},
        {'id': 'web-build', 'argv': ['npm', '--prefix', 'web', 'run', 'build']},
        {'id': 'console-guards', 'argv': ['python3', '-m', 'unittest',
         'packages.spine.tests.test_console_lexicon', 'packages.spine.tests.test_console_design']},
        {'id': 'oracle', 'argv': ['python3', 'evals/run_evals.py'], 'capture': 'disabled',
         'shards': 6, 'shard_index': None, 'retention': 'complete outer output only'},
        {'id': 'oracle-closure', 'operation': 'qualified continuous observation reconciliation'},
        {'id': 'replay', 'argv': ['python3', 'tools/stranger.py', 'replay', '--output',
         '<new-output>', '--reserved-worker', '<distinct-reserved-worker>']},
        {'id': 'revalidate', 'operation': 'unchanged Stage1 raw child validation'},
        {'id': 'ledger-snapshot', 'operation': 'canonical parser with full source residues'},
        {'id': 'finalize', 'operation': 'claims, resources, frozen payload and separate acknowledgement'},
    ]


def ledger_snapshot(text):
    """Use the exact canonical parser and witness grammar in a separate child.

    The complete text retains source qualifications/residues. parse(), not the
    structural TestCase or any database fixture, is invoked. The development
    child ignores Python environment overrides but uses existing dependencies;
    it is not evidence of a fresh private installation.
    """
    code = (
        'import json,sys; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); '
        'from packages.spine.tests import test_capability_ledger as c; '
        'text=sys.stdin.read(); rows,errors=c.parse(text); '
        'rows=[dict(r,selectors=[w for w in c._items(r["witness"]) if c.WITNESS.fullmatch(w)]) for r in rows]; '
        'print(json.dumps({"rows":rows,"refusals":errors}))')
    run = subprocess.run([sys.executable, '-E', '-c', code, str(ROOT)], input=text,
                         capture_output=True, text=True, timeout=30)
    if run.returncode:
        raise Refused('canonical parser unavailable')
    result = json.loads(run.stdout)
    if result['refusals'] or not result['rows']:
        raise Refused('canonical ledger parsing refused')
    ids = [r['id'] for r in result['rows']]
    if len(set(ids)) != len(ids):
        raise Refused('duplicate canonical row identity')
    return {'source_text': text, 'source_sha256': hashlib.sha256(text.encode()).hexdigest(),
            'rows': result['rows']}


def source_identity():
    """Read this checkout's explicit identities, never acquire or modify it."""
    from tools.stranger import check_source
    contract = check_source(ROOT)
    def git(*args):
        return subprocess.check_output(['git', '-C', str(ROOT), *args], text=True).strip()
    return {'commit': git('rev-parse', 'HEAD'), 'tree': git('rev-parse', 'HEAD^{tree}'),
            'bindings': contract['files']}


def _data(record):
    if set(record) != {'data', 'sha256'} or digest(record['data']) != record['sha256']:
        raise Refused('record digest/shape differs')
    return record['data']


def _need(condition, reason):
    if not condition:
        raise Refused(reason)


def _same_json(actual, expected):
    """Exact JSON value and types; Python treats False == 0 == 0.0."""
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(
            _same_json(actual[key], value) for key, value in expected.items())
    if isinstance(expected, list):
        return len(actual) == len(expected) and all(
            _same_json(a, e) for a, e in zip(actual, expected))
    return actual == expected


def _file(root, path):
    _need(isinstance(path, str) and path and '\\' not in path, 'invalid payload path')
    rel = PurePosixPath(path)
    _need(not rel.is_absolute() and str(rel) == path and
          all(p not in ('.', '..') for p in rel.parts), 'escaping payload path')
    full = root / path
    _need(not root.is_symlink() and all(not p.is_symlink() for p in [full, *full.parents]
                                      if p == root or root in p.parents), 'symlink payload')
    return full.read_bytes()


def _check_bytes(root, item):
    data = _file(root, item['path'])
    _need(type(item['bytes']) is int and len(data) == item['bytes'] and
          hashlib.sha256(data).hexdigest() == item['sha256'], 'payload bytes differ')


def _stages(report):
    records = report['stages']
    plans = command_plan()
    _need(len(records) == len(plans), 'missing or duplicated stage')
    chain = digest(report['source'])
    for i, (record, plan) in enumerate(zip(records, plans)):
        r = _data(record)
        _need(_same_json(r, {'index': i, 'id': plan['id'], 'run_id': report['run_id'],
                    'source': digest(report['source']), 'input': chain,
                    'plan': plan, 'exit': 0, 'kind': 'simulated'}) and type(r['exit']) is int,
              'failed, unknown, reordered, changed or foreign stage')
        chain = record['sha256']


def _claims(report, snapshot):
    _need(_same_json(_data(report['ledger']), snapshot), 'source ledger/residues changed')
    claims = _data(report['claims'])
    _need(len(claims) == len(snapshot['rows']), 'missing/extra claim')
    stories = _story_selectors()
    for claim, row in zip(claims, snapshot['rows']):
        _need(set(claim) == {'row', 'witnesses', 'reproduced'} and _same_json(claim['row'], row)
              and claim['reproduced'] is False, 'claim identity/state/promotion')
        wits = claim['witnesses']
        _need([w['selector'] for w in wits] == row['selectors'], 'witness loss or duplication')
        for w in wits:
            allowed = {'unavailable_in_this_replay'}
            if w['selector'] in stories:
                allowed.add('simulated_story_observation')
            _need(set(w) == {'selector', 'disposition'} and w['disposition'] in allowed,
                  'aggregate or unsupported named observation')


def _story_selectors():
    from packages.spine.tests.stranger_capture import REQUIRED
    return {'tests/' + name.rsplit('.', 2)[0].rsplit('.', 1)[1] + '.py::' +
            '::'.join(name.rsplit('.', 2)[1:]) for name in REQUIRED[:-1]}


def _resources(report):
    r = _data(report['resources'])
    _need(set(r) == {'kind', 'run_id', 'source', 'continuous', 'endpoint', 'objects', 'errors'},
          'resource record shape')
    _need(r['kind'] == 'simulated' and r['run_id'] == report['run_id'] and
          r['source'] == digest(report['source']) and r['continuous'] is True and
          isinstance(r['endpoint'], str) and bool(r['endpoint']) and r['errors'] == [],
          'unknown/imported/lost observation or cleanup error')
    ids = []
    _need(bool(r['objects']), 'no modeled object observations')
    for obj in r['objects']:
        _need(set(obj) == {'id', 'kind', 'owned', 'absent'} and
              isinstance(obj['id'], str) and bool(obj['id']) and
              obj['kind'] in ('process', 'container', 'volume') and
              obj['owned'] is True and obj['absent'] is True, 'unknown or unresolved object')
        ids.append(obj['id'])
    _need(len(ids) == len(set(ids)), 'duplicate/reused modeled identity')


def _copies(report, root):
    # The supplied anchor and its descendants, not all machine ancestors.
    _need(not root.is_symlink(), 'symlink payload anchor')
    unverified = []
    c = report['copy']; frozen = _data(c['payload']); receipt = _data(c['receipt'])
    _need(set(c) == {'payload', 'receipt', 'derivatives', 'original_stage1_revalidation_from_this_copy'},
          'copy shape')
    _need(set(frozen) == {'run_id', 'source', 'files'} and frozen['run_id'] == report['run_id']
          and frozen['source'] == digest(report['source']), 'foreign payload')
    _need(receipt == {'run_id': report['run_id'], 'source': digest(report['source']),
                     'payload': c['payload']['sha256'], 'acknowledged': True, 'kind': 'simulated'},
          'missing or foreign acknowledgement')
    _need(receipt['acknowledged'] is True, 'unknown acknowledgement')
    files = frozen['files']; paths = [f['path'] for f in files]
    _need(files and len(set(paths)) == len(paths), 'missing/duplicate frozen payload')
    _need(all(p not in ('receipt.json', 'report.json', 'manifest.json') for p in paths),
          'circular receipt/payload boundary')
    for f in files:
        _need(set(f) == {'path', 'category', 'bytes', 'sha256'} and
              f['category'] in ('operational', 'public_export', 'public_ca', 'public_proof'),
              'unadmitted payload category; never private keys/whole TSA directory')
        _check_bytes(root / 'raw', f)
    derived = c['derivatives']
    _need([d['path'] for d in derived] == paths, 'missing/duplicate derivative accounting')
    for original, d in zip(files, derived):
        _need(set(d) == {'path', 'original', 'bytes', 'sha256', 'transform', 'omission_reason'}
              and _same_json(d['original'], original), 'original/derivative identity changed')
        if d['sha256'] is None:
            _need(d['bytes'] is None and isinstance(d['omission_reason'], str) and
                  bool(d['omission_reason']) and d['transform'] == 'omitted', 'undeclared omission')
        else:
            _need(d['omission_reason'] is None, 'conflicting omission')
            _check_bytes(root / 'derivative', d)
            if original['category'] != 'operational':
                _need(d['transform'] == 'identity' and d['sha256'] == original['sha256'] and
                      d['bytes'] == original['bytes'], 'export/CA/proof transformation')
            else:
                _need(d['transform'] in ('identity', 'redact-paths-v1'), 'unknown transform')
                if d['transform'] == 'identity':
                    _need(d['sha256'] == original['sha256'] and d['bytes'] == original['bytes'],
                          'derivative relabelled original')
                else:
                    unverified.append({'path': d['path'], 'transform': d['transform']})
    _need(c['original_stage1_revalidation_from_this_copy'] is False,
          'derivative cannot carry original Stage1 validation')
    return unverified


def verify_report(report, *, expected_source, ledger_text, payload_root):
    """Public fail-closed boundary. Even a lawful model is never real completion.

    Expected source and ledger are independently supplied, not extracted from
    headline claims. Rehashing a record does not bypass semantic checks.
    """
    result = {'operation': 'simulated bookkeeping validation', 'model_valid': False,
              'required_measurements_complete': False, 'claims_accounted_for': False,
              'observed_resource_absence': False, 'normal_run_closure': False,
              'ceremony_complete': False, 'readiness_claimed': False,
              'production_refusals': ['unsupported resource backend'], 'refusals': [],
              'stage_exits': [], 'source_counts': {},
              'operational_redactions_verified': False,
              'unverified_operational_transforms': []}
    def check(name, fn):
        try:
            fn(); return True
        except (Refused, KeyError, IndexError, AttributeError, TypeError, ValueError, OSError, subprocess.SubprocessError) as exc:
            result['refusals'].append(name + ': ' + type(exc).__name__ + ': ' + str(exc))
            return False
    def identity():
        _need(set(report) == {'schema', 'mode', 'run_id', 'source', 'finalized', 'stages',
                              'ledger', 'claims', 'resources', 'copy', 'stage1',
                              'ceremony_complete', 'readiness_claimed'}, 'report shape')
        _need(type(report['schema']) is int and report['schema'] == 1 and report['mode'] == 'simulated' and
              isinstance(report['run_id'], str) and bool(report['run_id']) and
              report['source'] == expected_source and report['finalized'] is True and
              report['ceremony_complete'] is False and report['readiness_claimed'] is False,
              'source, mode, finalization or summary claim differs')
        _need(_same_json(report['stage1'],
                         {'ceremony_complete': False, 'resource_cleanup': 'unmeasured'}),
              'Stage1 scope promotion')
    check('identity', identity)
    def stages():
        result['stage_exits'] = [r.get('data', {}).get('exit') for r in report['stages']]
        _stages(report)
    check('stages', stages)
    def claims():
        snapshot = ledger_snapshot(ledger_text)
        _claims(report, snapshot)
        selectors = {w for row in snapshot['rows'] for w in row['selectors']}
        story = selectors & _story_selectors()
        result['source_counts'] = {'rows': len(snapshot['rows']), 'selectors': len(selectors),
                                   'story': len(story), 'nonstory': len(selectors - story)}
    result['claims_accounted_for'] = check('claims', claims)
    check('resources', lambda: _resources(report))
    def copies():
        result['unverified_operational_transforms'] = _copies(report, Path(payload_root))
    check('copy', copies)
    result['model_valid'] = not result['refusals']
    return result


def write_report(path, report):
    """Exclusive creation; a prior failed/partial attempt is never overwritten."""
    with Path(path).open('xb') as handle:
        handle.write(encoded(report) + b'\n')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    run = sub.add_parser('run'); run.add_argument('--output', type=Path, required=True)
    verify = sub.add_parser('verify')
    verify.add_argument('--report', type=Path, required=True)
    verify.add_argument('--payload-root', type=Path, required=True)
    sub.add_parser('plan')
    args = parser.parse_args(argv)
    try:
        if args.command == 'run':
            report = {'reason': 'unsupported resource backend', 'attempted_stages': [],
                      'ceremony_complete': False, 'readiness_claimed': False}
            write_report(args.output, report)
            print(json.dumps(report)); return 2
        if args.command == 'plan':
            print(json.dumps({'executable': False, 'stages': command_plan()}, indent=2)); return 0
        report = json.loads(args.report.read_bytes())
        result = verify_report(report, expected_source=source_identity(),
                               ledger_text=(ROOT / 'exchange/CAPABILITY_LEDGER.md').read_text(),
                               payload_root=args.payload_root)
        print(json.dumps(result, indent=2))
        return 2 if result['model_valid'] else 1
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print(json.dumps({'ceremony_complete': False, 'readiness_claimed': False,
                          'refusal': type(exc).__name__ + ': ' + str(exc)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
