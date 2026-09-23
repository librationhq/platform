"""Prepared deterministic parent-finalization probes; never starts a service.

Loads only the exact bound parent function AST. Socket, subprocess, process-group
and clock operations are inert local fakes. Result files remain in a new named
directory inside this packet. Root owns execution; no probe was run by its maker.
"""
import argparse
import ast
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUBJECT = OUTPUT = None


def exact_parent(subject):
    manifest = json.loads((HERE / 'runtime-sources.json').read_text())
    if subject == 'successor':
        path, expected = HERE / 'run.py', manifest['harness_sha256']
    else:
        entry = manifest['inputs']['record-native-predecessor-harness']
        path, expected = ROOT / entry['path'], entry['sha256']
    source = path.read_bytes()
    if hashlib.sha256(source).hexdigest() != expected:
        raise RuntimeError('Probe subject differs from its exact binding')
    functions = [node for node in ast.parse(source, filename=str(path)).body
                 if isinstance(node, ast.FunctionDef) and node.name == 'parent']
    if len(functions) != 1:
        raise RuntimeError('Expected exactly one bound parent function')
    return path, compile(ast.Module(body=functions, type_ignores=[]), str(path), 'exec')


class ParentFinalization(unittest.TestCase):
    def exercise(self, injected):
        case = 'normal' if injected is None else injected.__name__
        folder = OUTPUT / case
        folder.mkdir(exist_ok=False)
        target, parent_code = exact_parent(SUBJECT)
        worker, label = 4330, 'member-native-fictional-fixed-label'
        name = 'spine-member-native-pg-4330'
        state = {'present': False, 'inspected': False, 'removed': False,
                 'calls': [], 'hash_calls': [], 'process_group_calls': []}
        manifest = {'inputs': {'probe:first': {'path': 'first', 'sha256': 'first'},
                               'probe:second': {'path': 'second', 'sha256': 'second'}},
                    'external_inputs': {}, 'sql_order': [], 'harness_sha256': 'fake-harness'}

        def fake_run(command, **kwargs):
            if len(state['calls']) >= 16 or command[0] != 'docker':
                raise AssertionError('Unexpected fake command or exceeded finite command budget')
            state['calls'].append(command)
            verb = command[1]
            if verb == 'ps':
                stdout = name + '\n' if state['present'] else ''
            elif command[1:3] == ['image', 'inspect']:
                stdout = 'fake-image\n'
            elif verb == 'run':
                self.assertEqual(command[command.index('--name') + 1], name)
                self.assertIn('libration.candidate=' + label, command)
                self.assertIn('--pull=never', command)
                state['present'] = True
                stdout = 'fictional-container\n'
            elif command[1:4] == ['exec', name, 'pg_isready']:
                stdout = ''
            elif verb == 'inspect':
                self.assertTrue(state['present'])
                self.assertEqual(command[-1], name)
                self.assertIn('libration.candidate', command[3])
                state['inspected'] = True
                stdout = label + '\n'
            elif verb == 'rm':
                self.assertEqual(command, ['docker', 'rm', '-f', '-v', name])
                self.assertTrue(state['inspected'], 'Disposal must first check this exact label')
                self.assertTrue(state['present'])
                state['present'], state['removed'] = False, True
                stdout = name + '\n'
            else:
                raise AssertionError('Unexpected fake Docker command: ' + repr(command))
            return SimpleNamespace(stdout=stdout, returncode=0)

        class FakeSocket:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def bind(self, address):
                if address != ('127.0.0.1', 5501 + worker):
                    raise AssertionError('Unexpected fake bind')

        class FakeChild:
            pid, returncode = 424242, 0

            def __init__(self, command, **kwargs):
                if '--child' not in command or not kwargs['start_new_session']:
                    raise AssertionError('Unexpected fake child launch')
                child_output = folder / 'run' / 'child-results.json'
                child_output.write_text(json.dumps({'successful': True, 'http_thread_stopped': True,
                                                     'stop_reason': 'fictional_no_service_child'}) + '\n')

            def wait(self, timeout):
                return 0

        def fake_killpg(pid, sig):
            self.assertEqual(pid, FakeChild.pid)
            state['process_group_calls'].append([pid, sig])
            raise ProcessLookupError('No actual process group exists')

        def fake_unchanged(path, expected):
            state['hash_calls'].append(str(path))
            if injected is not None and Path(path).name == 'first':
                return False  # Preserve a discovered drift before interruption.
            if injected is not None and Path(path).name == 'second':
                raise injected('Injected during final drift collection')
            return True

        def no_sleep(*args):
            raise AssertionError('The finite ready fake must not sleep')

        namespace = {'__file__': str(target), 'HERE': folder, 'ROOT': folder,
                     'MANIFEST': folder / 'not-read-manifest.json', 'IMAGE': 'fake-image',
                     'Path': Path, 'json': json, 'inputs': lambda: manifest,
                     'digest': lambda path: 'fake-manifest', 'unchanged': fake_unchanged,
                     'uuid4': lambda: 'fictional-fixed-label',
                     'time': SimpleNamespace(monotonic=lambda: 100.0, sleep=no_sleep),
                     'socket': SimpleNamespace(socket=FakeSocket),
                     'subprocess': SimpleNamespace(run=fake_run, Popen=FakeChild,
                                                   STDOUT=-2, TimeoutExpired=TimeoutError),
                     'os': SimpleNamespace(environ={'PATH': ''}, killpg=fake_killpg),
                     'signal': SimpleNamespace(SIGTERM=15, SIGKILL=9),
                     'sys': SimpleNamespace(executable='never-executed-python')}
        exec(parent_code, namespace)
        outcome = {'return_code': None, 'escaped_exception': None, 'record': None}
        stream = io.StringIO()
        try:
            with redirect_stdout(stream):
                outcome['return_code'] = namespace['parent'](SimpleNamespace(worker=worker, run='run', suite='native'))
        except BaseException as exc:
            outcome['escaped_exception'] = type(exc).__name__ + ': ' + str(exc)
        result_path = folder / 'run' / 'results.json'
        if result_path.is_file():
            outcome['record'] = json.loads(result_path.read_text())
        outcome.update(subject=SUBJECT, injected=None if injected is None else injected.__name__,
                       fake_operations=state, captured_stdout=stream.getvalue(),
                       actual_subprocesses=0, actual_sockets=0, actual_containers=0)
        (folder / 'probe-evidence.json').write_text(json.dumps(outcome, indent=2) + '\n')
        self.assertTrue(state['inspected'], 'Label check was bypassed')
        self.assertTrue(state['removed'], 'Owned disposal was bypassed')
        self.assertFalse(state['present'])
        self.assertIsNone(outcome['escaped_exception'])
        self.assertIsNotNone(outcome['record'], 'Final failure evidence was bypassed')
        self.assertTrue(outcome['record']['owned_worker_absent'])
        return outcome

    def test_keyboard_interrupt_during_drift_keeps_cleanup_and_failure_evidence(self):
        result = self.exercise(KeyboardInterrupt)
        self.assertEqual(result['return_code'], 1)
        self.assertFalse(result['record']['successful'])
        self.assertFalse(result['record']['drift_check_complete'])
        self.assertEqual(result['record']['input_changes'], ['probe:first'])
        self.assertIn('KeyboardInterrupt: Injected during final drift collection', result['record']['drift_error'])

    def test_unexpected_drift_error_keeps_cleanup_and_failure_evidence(self):
        result = self.exercise(RuntimeError)
        self.assertEqual(result['return_code'], 1)
        self.assertFalse(result['record']['successful'])
        self.assertFalse(result['record']['drift_check_complete'])
        self.assertEqual(result['record']['input_changes'], ['probe:first'])
        self.assertIn('RuntimeError: Injected during final drift collection', result['record']['drift_error'])

    def test_clean_complete_path_retains_success_and_labelled_disposal(self):
        result = self.exercise(None)
        self.assertEqual(result['return_code'], 0)
        self.assertTrue(result['record']['successful'])
        self.assertEqual(result['record']['input_changes'], [])
        self.assertNotIn('drift_error', result['record'])
        if SUBJECT == 'successor':
            self.assertTrue(result['record']['drift_check_complete'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--subject', choices=('predecessor', 'successor'), required=True)
    parser.add_argument('--run', required=True)
    args = parser.parse_args()
    if not args.run.isascii() or not args.run.isalnum():
        raise SystemExit('Use a new simple run directory name')
    SUBJECT, OUTPUT = args.subject, HERE / args.run
    OUTPUT.mkdir(exist_ok=False)
    unittest.main(argv=['test_cleanup.py'], verbosity=2)
