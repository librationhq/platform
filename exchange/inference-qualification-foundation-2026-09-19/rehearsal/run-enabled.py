"""Qualification-candidate stdlib rehearsal; no DB, network or target process."""
import ast
import hashlib
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import signal
import sys
import time

CORE = Path(__file__).resolve()
HERE = CORE.parent
ROOT = HERE.parents[2]
SELECTION = HERE / 'SELECTION-enabled.json'
RUNTIME = ROOT / 'exchange/living-loop-runtime-qualification-2026-09-19'
HELPER = RUNTIME / 'preflight-v5.py'
HELPER_SHA = '82a8d306769d4f47f44a381a6c31096b1910e2daac12a1e4374dd5db8a4355ec'
RUNTIME_SHA = '9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946'
PYTHON = Path('/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python')
PYTHON_SHA = '30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e'
FUNCTIONS = ('digest', 'drift', 'pinned_items', 'load_manifest', 'require_flags',
    'install_import_gate', 'module_origins', 'forbid_external_actions', 'native_images')


def snapshot(path, sha):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise RuntimeError('A bound source or manifest snapshot changed.')
    return raw


def reuse(selection):
    origin = selection['instrument_source']
    source = snapshot(ROOT / origin['path'], origin['sha256']).decode()
    tree = ast.parse(source)
    nodes = []
    for name, spec in selection['reused_functions'].items():
        matches = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
        if len(matches) != 1:
            raise RuntimeError('The finite reused function is ambiguous.')
        node = matches[0]
        if (node.lineno != spec['first_line'] or node.end_lineno != spec['last_line']
                or hashlib.sha256(ast.get_source_segment(source, node).encode()).hexdigest() != spec['sha256']):
            raise RuntimeError('The reused function span differs.')
        if name == 'parent':
            matches = [n for n in node.body if isinstance(n, ast.Assign)
                and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id == 'directory']
            if len(matches) != 1 or ast.unparse(matches[0].value) != selection['parent_directory_before']:
                raise RuntimeError('The one parent-directory adaptation differs.')
            matches[0].value = ast.copy_location(ast.Name(id='HERE', ctx=ast.Load()), matches[0].value)
            if hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest() != selection['adapted_parent_ast_sha256']:
                raise RuntimeError('The adapted parent body differs.')
        nodes.append(node)
    if set(selection['reused_functions']) != {'helpers', 'parent'}:
        raise RuntimeError('Only the reviewed helper loader and bounded parent are reused.')
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])),
                 str(ROOT / origin['path']), 'exec'), globals())


def inputs(variant, runner_sha, selection_sha, h):
    selection = json.loads(snapshot(SELECTION, selection_sha))
    if variant != 'candidate' or selection['core']['sha256'] != runner_sha:
        raise RuntimeError('The finite variant or source binding differs.')
    snapshot(CORE, runner_sha)
    bound = h['load_manifest'](HELPER_SHA, RUNTIME_SHA)
    h['PLUGIN_ENVIRONMENT'] = {}
    prep = json.loads(snapshot(ROOT / selection['preparation']['path'], selection['preparation']['sha256']))
    modules = prep['required_selected_modules']
    if (set(modules) != {'qualification_candidates', 'qualification_candidate_contracts'}
            or prep['module_count'] != 2 or prep['test_count'] != 14 or prep.get('schema_setup', [])
            or len(set(prep['test_ids'])) != 14 or selection['test_ids'] != sorted(prep['test_ids'])
            or selection['module_inventory'] != modules):
        raise RuntimeError('Exact two-module/fourteen-method preparation differs.')
    refs = []
    def references(value):
        if isinstance(value, dict):
            if 'path' in value and 'sha256' in value:
                refs.append(value)
            for nested in value.values():
                references(nested)
        elif isinstance(value, list):
            for nested in value:
                references(nested)
    references(selection)
    references(prep)
    refs += [{'path': str(SELECTION), 'sha256': selection_sha}, *bound['files'],
        *bound['wheels'], *bound['installation_evidence'], *bound['host_system']['evidence']]
    unique = {}
    for item in refs:
        path = (ROOT / item['path']).resolve()
        raw = snapshot(path, item['sha256'])
        if 'bytes' in item and len(raw) != item['bytes']:
            raise RuntimeError('Prepared input length differs.')
        if unique.setdefault(str(path), item['sha256']) != item['sha256']:
            raise RuntimeError('Conflicting input hashes.')
    items = [{'path': path, 'sha256': sha} for path, sha in unique.items()]
    for ref in selection['prerequisites']:
        if ref.get('requires_passed') and json.loads((ROOT / ref['path']).read_text()).get('passed') is not True:
            raise RuntimeError('A selected runtime prerequisite did not pass.')
    bound['modules'] = {name: {'path': str((ROOT / ref['path']).resolve()), 'package': False}
                        for name, ref in modules.items()}
    bound['files'] = items
    return HERE, selection, prep, bound, items


def child(variant, runner_sha, selection_sha):
    output, started = HERE / 'run01', time.monotonic()
    evidence = {'passed': False, 'tests_completed': False, 'runner_sha256': runner_sha,
                'selection_sha256': selection_sha, 'audit_refusals': []}
    h = check = bound = None
    items, threads_before = [], None
    try:
        h = helpers()
        h['require_flags'](output / 'child-pycache-absent')
        _, selection, prep, bound, items = inputs(variant, runner_sha, selection_sha, h)
        def audit(event, args):
            try:
                h['forbid_external_actions'](event, args)
                if event == 'socket.__new__':
                    raise RuntimeError('Socket creation is outside the candidate rehearsal.')
            except RuntimeError:
                evidence['audit_refusals'].append(event)
                raise
        sys.addaudithook(audit)
        check = h['install_import_gate'](bound, HELPER_SHA)
        sys.path[:] = [bound['stdlib'], str(Path(bound['stdlib']) / 'lib-dynload')]
        before = h['module_origins'](check)
        host_before = []
        evidence['native_images_before_subject'] = h['native_images'](bound, host_observations=host_before)
        evidence['host_system_images_before_subject'] = host_before
        evidence['host_system_product'] = bound['host_system']['product']
        evidence['host_system_kernel'] = bound['host_system']['kernel']
        import io
        import threading
        import unittest
        threads_before = set(threading.enumerate())
        module = importlib.import_module('qualification_candidate_contracts')
        suite = unittest.defaultTestLoader.loadTestsFromModule(module)
        def ids(value):
            return [item for sub in value for item in ids(sub)] if isinstance(value, unittest.TestSuite) else [value.id()]
        if ids(suite) != selection['test_ids']:
            raise RuntimeError('Discovered methods differ from the exact fourteen identities.')
        seen = []
        class Results(unittest.TextTestResult):
            def startTest(self, test):
                seen.append(test.id())
                super().startTest(test)
        transcript = io.StringIO()
        result = unittest.TextTestRunner(stream=transcript, verbosity=2, resultclass=Results).run(suite)
        (output / 'tests.txt').write_text(transcript.getvalue())
        evidence['tests'] = {'ids': seen, 'tests_run': result.testsRun, 'successful': result.wasSuccessful(),
            'failures': [{'id': t.id(), 'traceback': text} for t, text in result.failures],
            'errors': [{'id': t.id(), 'traceback': text} for t, text in result.errors],
            'skipped': [(t.id(), why) for t, why in result.skipped],
            'expected_failures': [(t.id(), text) for t, text in result.expectedFailures],
            'unexpected_successes': [t.id() for t in result.unexpectedSuccesses]}
        if (seen != selection['test_ids'] or result.testsRun != 14 or result.skipped
                or result.expectedFailures or result.unexpectedSuccesses):
            raise RuntimeError('A test was missing, skipped or treated as an expected failure.')
        evidence['tests_completed'] = True
        evidence['passed'] = result.wasSuccessful()
    except BaseException as exc:
        evidence['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        if threads_before is not None:
            evidence['new_live_threads'] = [t.name for t in threading.enumerate() if t not in threads_before]
            evidence['passed'] = bool(evidence['passed'] and not evidence['new_live_threads'])
        if check is not None:
            try:
                h['PLUGIN_ENVIRONMENT'] = bound['plugin_environment']
                try:
                    h['load_manifest'](HELPER_SHA, RUNTIME_SHA)
                finally:
                    h['PLUGIN_ENVIRONMENT'] = {}
                evidence['host_identity_revalidated'] = True
                after = h['module_origins'](check)
                evidence['module_origins'] = after
                evidence['startup_module_drift'] = [name for name in before if before[name] != after.get(name)]
                if any(Path(x['file']).is_relative_to(Path(bound['site_packages'])) for x in after.values() if 'file' in x):
                    raise RuntimeError('No site-package module is admitted to this stdlib rehearsal.')
                host_after = []
                evidence['native_images_after_tests'] = h['native_images'](bound, host_observations=host_after)
                evidence['host_system_images_after_tests'] = host_after
                evidence['passed'] = bool(evidence['passed'] and not evidence['startup_module_drift'])
            except BaseException as exc:
                evidence['final_origin_error'] = {'type': type(exc).__name__, 'message': str(exc)}
                evidence['passed'] = False
        observed = check.observed_files if check is not None else {}
        evidence['observed_runtime_files'] = observed
        evidence['runtime_file_drift'] = h['drift']([{'path': p, 'sha256': s} for p, s in observed.items()]) if h else ['helper unavailable']
        evidence['input_drift'] = h['drift'](items) if h else ['helper unavailable']
        evidence['cache_directory_created'] = (output / 'child-pycache-absent').exists()
        evidence['passed'] = bool(evidence['passed'] and not evidence['runtime_file_drift']
            and not evidence['input_drift'] and not evidence['audit_refusals'] and not evidence['cache_directory_created'])
        evidence['elapsed_seconds'] = time.monotonic() - started
        (output / 'child-results.json').write_text(json.dumps(evidence, indent=2) + '\n')
    return 0 if evidence['passed'] else 1


def main(args):
    is_child = args[:1] == ['--child']
    if is_child:
        if len(args) != 7 or args[1:3] != ['--variant', 'candidate'] or Path.cwd() != HERE / 'run01':
            raise SystemExit('The child requires its exact variant and parent-owned output directory.')
        args = args[3:]
    if (len(args) != 4 or args[0] != '--runner-sha' or args[2] != '--selection-sha'
            or any(len(s) != 64 or any(c not in '0123456789abcdef' for c in s) for s in (args[1], args[3]))):
        raise SystemExit('Externally supplied runner and selection SHA256 pins are required.')
    snapshot(CORE, args[1])
    selection = json.loads(snapshot(SELECTION, args[3]))
    if selection['execution_enabled'] is not True or len(selection['required_reviews']) != 2:
        raise SystemExit('UNEXECUTABLE PREPARATION: source and instrument reviews must be bound in an enabled successor.')
    for ref in selection['required_reviews']:
        snapshot(ROOT / ref['path'], ref['sha256'])
    reuse(selection)
    return (child if is_child else parent)('candidate', args[1], args[3])


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
