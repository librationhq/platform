"""Independent narrow discovery recheck. No tests, Docker or DB are executed."""
import ast
import collections
import copy
import hashlib
import importlib.abc
import importlib.util
import inspect
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import textwrap
import unittest

OUT = Path(__file__).resolve().parent
V2 = OUT.parent
V1 = V2.parent
ROOT = OUT.parents[4]
TARGET = 'packages/spine/tests/test_terminal_holds.py'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
EXPECTED = {
    'README.md': '306629e7d713d99496aa25fd2132abc8b922234e42c63d1c4219ab268d61148e',
    'candidate.patch': 'a376e07e8c4c6a19d0fe872e1260b7016f53c8e697f93aeafe61354b1a09c306',
    'own-delta.patch': '6e81fd2cf3c3d0922c1b80712a4730f148b266d09aa74f48ed0f981f2d0b682d',
    'source-manifest.json': 'd18664ea7d0f388fcf9160d8bf95cb6da8ec2f8e6f4ee95a479fc86e17475c87',
}
for name, expected in EXPECTED.items():
    assert sha(V2 / name) == expected, name
assert sha(V1 / 'source-manifest.json') == '0bde1dc90ca5f579d484fbbb3bd7baf27c4b7d6f3153a8590b1622f88fa0fe5d'
assert not (OUT / 'results.json').exists(), 'Preserve prior capture'
old = json.loads((V1 / 'source-manifest.json').read_text())
new = json.loads((V2 / 'source-manifest.json').read_text())
assert set(old['files']) == set(new['files']) and len(new['files']) == 34
sources = {}
changed = []
originals = {}
for rel, item in new['files'].items():
    source = ROOT / item['candidate_path']
    assert sha(source) == item['candidate_sha256'], rel
    previous = old['files'][rel]
    assert sha(ROOT / previous['candidate_path']) == previous['candidate_sha256'], rel
    if item['candidate_sha256'] != previous['candidate_sha256']:
        changed.append(rel)
    if item['source_sha256'] is not None:
        assert sha(ROOT / rel) == item['source_sha256'], rel
        originals[rel] = item['source_sha256']
    else:
        assert not (ROOT / rel).exists(), rel
    sources[rel] = source
assert changed == [TARGET]

# Independently apply the exact submitted patches to only finite exchange
# copies. This is mechanical composition evidence, not a product edit.
reconstructed = {}
for mode, patch_name in (('cumulative', 'candidate.patch'), ('narrow', 'own-delta.patch')):
    dest = OUT / 'reconstruction' / mode
    assert not dest.exists(), 'Preserve prior reconstruction'
    dest.mkdir(parents=True)
    rels = list(new['files']) if mode == 'cumulative' else [TARGET]
    for rel in rels:
        if mode == 'narrow':
            before = ROOT / old['files'][rel]['candidate_path']
        elif new['files'][rel]['source_sha256'] is None:
            continue
        else:
            before = ROOT / rel
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(before, target)
    proc = subprocess.run(['patch', '-p1', '--batch', '-i', str(V2 / patch_name)],
                          cwd=dest, text=True, capture_output=True)
    (OUT / ('patch-' + mode + '.txt')).write_text(proc.stdout + proc.stderr)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert all(sha(dest / rel) == new['files'][rel]['candidate_sha256'] for rel in rels)
    reconstructed[mode] = {'outputs': len(rels), 'exact_manifest_match': True, 'patch_sha256': sha(V2 / patch_name)}

def methods(path):
    return {cls.name + '.' + method.name: method
            for cls in ast.parse(path.read_text()).body if isinstance(cls, ast.ClassDef)
            for method in cls.body if isinstance(method, ast.FunctionDef) and method.name.startswith('test_')}

old_source = ROOT / old['files'][TARGET]['candidate_path']
old_methods, new_methods = methods(old_source), methods(sources[TARGET])
assert set(old_methods) == set(new_methods) and len(new_methods) == 33
different = [name for name in old_methods
             if ast.dump(old_methods[name], include_attributes=False) != ast.dump(new_methods[name], include_attributes=False)]
legacy = 'Storage.test_legacy_preflight_refuses_without_rewriting_then_clean_install'
assert different == [legacy]
before, after = copy.deepcopy(old_methods[legacy]), copy.deepcopy(new_methods[legacy])
expected_assignment = ast.parse("migration=next(path for path in db_util.MIGRATIONS if path.name=='0126_committed_cards_keep_their_holds.sql')").body[0]
assert ast.dump(after.body[0], include_attributes=False) == ast.dump(expected_assignment, include_attributes=False)
before.body = before.body[1:]
after.body = after.body[1:]
assert ast.dump(before, include_attributes=False) == ast.dump(after, include_attributes=False)

# Install our own finite import finder, not the maker's runner. Block runtime
# boundaries so ordinary loading cannot quietly start a service or fixture.
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
os.environ.update(PYTHONDONTWRITEBYTECODE='1', SPINE_TEST_WORKER='4296',
                  SPINE_DATABASE_URL='postgresql://postgres:test@127.0.0.1:9797/postgres',
                  SPINE_SESSION_SECRET='fictional-discovery-only-secret',
                  SPINE_PAGE_BASE_URL='https://notice.example.edu')
class FiniteFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        source = sources.get(fullname.replace('.', '/') + '.py')
        return importlib.util.spec_from_file_location(fullname, source) if source else None
sys.meta_path.insert(0, FiniteFinder())
from packages.spine.tests import db_util
import psycopg
boundary_calls = []
def forbidden(*args, **kwargs):
    boundary_calls.append('runtime boundary attempted')
    raise AssertionError('No database, subprocess or network belongs in this discovery check')
db_util.start_db = db_util.stop_db = db_util._run = forbidden
psycopg.connect = forbidden
subprocess.Popen = forbidden
socket.socket.connect = socket.socket.connect_ex = forbidden
db_util.MIGRATIONS.extend(path for rel, path in sources.items()
                          if rel.endswith('.sql') and path not in db_util.MIGRATIONS)
db_util.MIGRATIONS.sort(key=lambda path: path.name)
selected = [p for p in db_util.MIGRATIONS if p.name == '0126_committed_cards_keep_their_holds.sql']
assert len(selected) == 1 and selected[0] == sources['db/migrations/0126_committed_cards_keep_their_holds.sql']

def cases(suite):
    for child in suite:
        if isinstance(child, unittest.TestSuite):
            yield from cases(child)
        else:
            yield child

def describe(suite):
    ids = [case.id() for case in cases(suite)]
    names = ['.'.join(name.split('.')[-2:]) for name in ids]
    return {'count': len(ids), 'unique': len(set(ids)),
            'counts_by_class': dict(sorted(collections.Counter(name.split('.')[-2] for name in ids).items())),
            'test_ids': ids, 'class_method_ids': names,
            'missing_own': sorted(set(new_methods) - set(names)),
            'extra': sorted(set(names) - set(new_methods))}

loader = unittest.TestLoader()
named = loader.loadTestsFromName('packages.spine.tests.test_terminal_holds')
assert not loader.errors, loader.errors
module = sys.modules['packages.spine.tests.test_terminal_holds']
named_result = describe(named)
assert named_result['count'] == named_result['unique'] == 33
assert not named_result['missing_own'] and not named_result['extra']

discovery_loader = unittest.TestLoader()
discovered = discovery_loader.discover(str(sources[TARGET].parent), pattern='test_terminal_holds.py')
assert not discovery_loader.errors, discovery_loader.errors
discovered_result = describe(discovered)
assert discovered_result['count'] == discovered_result['unique'] == 33
assert sorted(discovered_result['class_method_ids']) == sorted(named_result['class_method_ids'])

spec = importlib.util.spec_from_file_location('reviewer_predecessor_terminal_holds', old_source)
old_module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = old_module
spec.loader.exec_module(old_module)
old_result = describe(unittest.TestLoader().loadTestsFromModule(old_module))
assert old_result['count'] == 223 and len(old_result['extra']) == 190

# Borrowed functions are the SAME objects, classmethod receivers are the new
# test class, and no inherited test_ method remains. Check transitive direct
# self.method calls so omitted helper aliases cannot hide behind discovery.
fixtures = {
    'Storage': module.holds_fixture.Holds,
    'ReviewLocks': module.holds_fixture.Holds,
    'NoticeLocks': module.notice_fixture.NoticeActionReview,
    'CorrectionDependency': module.correction_fixture.Confession,
}
helper_identity = {}
helper_calls = {}
for name, origin in fixtures.items():
    cls = getattr(module, name)
    old_cls = getattr(old_module, name)
    assert cls.__bases__ == (unittest.TestCase,)
    assert cls.setUpClass.__func__ is origin.setUpClass.__func__
    assert cls.tearDownClass.__func__ is origin.tearDownClass.__func__
    assert cls.setUpClass.__self__ is cls and cls.tearDownClass.__self__ is cls
    checked = []
    for attr, value in cls.__dict__.items():
        if attr.startswith('test_') or not callable(value) or isinstance(value, type):
            continue
        if inspect.isfunction(value) and value.__module__ == module.__name__:
            continue
        # All function helpers/setup callbacks are retained exact objects.
        if hasattr(old_cls, attr):
            assert value is getattr(old_cls, attr), (name, attr)
            checked.append(attr)
    if name == 'CorrectionDependency':
        assert cls._n == old_cls._n == module.correction_fixture.Confession._n == 0
    missing = []
    direct_calls = set()
    for attr in dir(cls):
        value = getattr(cls, attr)
        fn = value.__func__ if inspect.ismethod(value) else value
        if not inspect.isfunction(fn) or not fn.__module__.startswith(('packages.spine', 'test_terminal_holds')):
            continue
        try:
            tree = ast.parse(textwrap.dedent(inspect.getsource(fn)))
        except (OSError, TypeError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id == 'self':
                called = node.func.attr
                direct_calls.add(called)
                if not callable(getattr(cls, called, None)):
                    missing.append(called)
    assert not missing, (name, missing)
    helper_identity[name] = {'borrowed_function_ids_match_v1': sorted(checked),
                             'classmethods_same_function_new_receiver': True,
                             'base': 'unittest.TestCase'}
    helper_calls[name] = sorted(direct_calls)
assert not boundary_calls
loaded_files = {}
for mod in list(sys.modules.values()):
    path = getattr(mod, '__file__', None)
    if path:
        path = Path(path).resolve()
        if path.is_relative_to(ROOT / 'packages/spine') or path in sources.values():
            if path.suffix == '.py':
                loaded_files[str(path)] = sha(path)
result = {'status': 'independent discovery-only recheck; no PG or tests executed',
          'python': sys.version, 'subject_hashes': EXPECTED,
          'source_sha256': sha(sources[TARGET]), 'changed_targets': changed,
          'unchanged_targets': len(sources) - 1, 'reconstruction': reconstructed,
          'v1_ordinary_module_loading': old_result,
          'v2_ordinary_module_loading': named_result,
          'v2_exact_file_discovery': discovered_result,
          'test_bodies': {'same_test_names': 33, 'fully_AST_identical': 32,
                          'legacy_only_first_assignment_changes': True,
                          'legacy_rest_including_assertions_AST_identical': True,
                          'exact_0126_selected_sha256': sha(selected[0])},
          'helper_identity': helper_identity, 'direct_self_call_inventory': helper_calls,
          'runtime_boundary_calls': boundary_calls,
          'candidate_inputs': {str(p): sha(p) for p in sources.values()},
          'originals': originals, 'loaded_public_python_inputs': loaded_files,
          'checker_sha256': sha(Path(__file__))}
(OUT / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k: result[k] for k in ('status', 'source_sha256', 'changed_targets', 'unchanged_targets', 'test_bodies')}, indent=2))
print('V1 ordinary count223; V2 named and discovered counts33; exact class counts:', named_result['counts_by_class'])
print('No runtime boundary calls; no Docker or PostgreSQL started. Results saved under reviewer-one only.')
