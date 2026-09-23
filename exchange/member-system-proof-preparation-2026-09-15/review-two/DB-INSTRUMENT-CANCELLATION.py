"""Unexecuted modeled-disposal probe; no real subprocess, signal, socket or DB.

Run the exact parent and signal-handler ASTs with inert system boundaries. Invoke
the handler during post-TERM waiting; preserve actual result files in this folder.
"""
import argparse
import ast
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import shutil
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
SUBJECTS = {
    'predecessor': ('run_db-before-interruption-cure.py', 'b0af236a9087f52ce8ff7bb93d45ba42dcccf266f5aee7d2c0ba8f59cbc28d8c'),
    'successor': ('run_db.py', '5b3bdd713718cdfe4788a63c6c7620d7c8d863657a8fe34eef47535541cec0ab'),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--subject', choices=SUBJECTS, required=True)
    parser.add_argument('--run', required=True)
    args = parser.parse_args()
    if not args.run.isascii() or not args.run.isalnum():
        raise SystemExit('Use a new alphanumeric run name')
    name, expected = SUBJECTS[args.subject]
    source = HERE.parent / name
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise SystemExit('Exact reviewed subject hash changed')
    tree = ast.parse(raw, filename=str(source))
    parents = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'parent']
    handlers = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == 'interrupted']
    assert len(parents) == len(handlers) == 1
    code = compile(ast.Module(body=parents + handlers, type_ignores=[]), str(source), 'exec')
    output = HERE / args.run
    output.mkdir(exist_ok=False)
    clock = [100.0]
    state = {'present': False, 'label_checked': False, 'group_alive': True,
             'calls': [], 'group_signals': [], 'waits': [], 'scratch_removal_after_group_exit': None}
    container, label = 'spine-system-proof-pg-4332', 'system-proof-fictional-label'

    def fake_run(command, **kwargs):
        assert command[0] == 'MODELED_DOCKER' and len(state['calls']) < 16
        state['calls'].append(command)
        if command[1] == 'ps':
            stdout = container if state['present'] else ''
        elif command[1:3] == ['image', 'inspect']:
            stdout = 'modeled-image'
        elif command[1] == 'run':
            assert command[command.index('--name') + 1] == container
            assert '--pull=never' in command and 'libration.candidate=' + label in command
            state['present'], stdout = True, 'modeled-container'
        elif command[1:4] == ['exec', container, 'pg_isready']:
            stdout = ''
        elif command[1] == 'inspect':
            assert command[-1] == container and 'libration.candidate' in command[3]
            state['label_checked'], stdout = True, label
        elif command[1] == 'rm':
            assert command == ['MODELED_DOCKER', 'rm', '-f', '-v', container]
            assert state['label_checked']
            state['present'], stdout = False, container
        else:
            raise AssertionError('Unexpected modeled command')
        return SimpleNamespace(stdout=stdout, returncode=0)

    class WaitExpired(Exception):
        pass

    class Child:
        pid, returncode = 10101, None

        def __init__(self, command, **kwargs):
            assert '--child' in command and kwargs['start_new_session']

        def poll(self):
            return self.returncode

        def wait(self, timeout):
            assert len(state['waits']) < 5
            state['waits'].append(timeout)
            if timeout == 3:
                namespace['interrupted'](15, None)  # Exact handler; no OS signal.
                raise WaitExpired('Modeled child still alive after TERM')
            if timeout == 5:
                assert not state['group_alive']
                self.returncode = -9
                return -9
            clock[0] += 121
            raise WaitExpired('Modeled main wait expires')

    def fake_killpg(pid, sig):
        assert pid == Child.pid
        state['group_signals'].append(sig)
        if sig == 9:
            state['group_alive'] = False

    class Socket:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def bind(self, address):
            assert address == ('127.0.0.1', 9833)

    def remove_scratch(path):
        assert path == output / 'run' / 'scratch'
        state['scratch_removal_after_group_exit'] = not state['group_alive']
        shutil.rmtree(path)  # Only this probe's newly created empty directory.

    def no_sleep(*args):
        raise AssertionError('The ready fixture must not sleep')

    namespace = {'__file__': str(source), 'BASE': output, 'Path': Path, 'json': json,
                 'PYTHON': 'MODELED_PYTHON', 'DOCKER': 'MODELED_DOCKER', 'IMAGE': 'modeled-image',
                 'WORKER': 4332, 'PORT': 9833, 'BOUND_SHA': 'modeled-bound', '_interrupted': None,
                 'inputs': lambda: {'files': [], 'sql': [], 'imports': {}},
                 'digest': lambda path: 'modeled-bound', 'uuid4': lambda: 'fictional-label',
                 'time': SimpleNamespace(monotonic=lambda: clock[0], sleep=no_sleep),
                 'socket': SimpleNamespace(socket=Socket), 'os': SimpleNamespace(killpg=fake_killpg),
                 'signal': SimpleNamespace(SIGTERM=15, SIGKILL=9),
                 'shutil': SimpleNamespace(rmtree=remove_scratch),
                 'subprocess': SimpleNamespace(run=fake_run, Popen=Child, STDOUT=-2, TimeoutExpired=WaitExpired)}
    exec(code, namespace)
    captured = io.StringIO()
    outcome = {'subject': args.subject, 'subject_sha256': expected, 'escaped': None, 'exit_code': None}
    try:
        with redirect_stdout(captured):
            outcome['exit_code'] = namespace['parent']('run')
    except BaseException as exc:
        outcome['escaped'] = type(exc).__name__ + ': ' + str(exc)
    result = output / 'run' / 'results.json'
    outcome.update(modeled_operations=state, stdout=captured.getvalue(),
                   durable_parent_result=json.loads(result.read_text()) if result.is_file() else None,
                   real_processes=0, real_sockets=0, real_containers=0, real_signals=0)
    checks = {
        'did_not_escape': outcome['escaped'] is None,
        'term_then_kill': state['group_signals'] == [15, 9],
        'final_reap': state['waits'][-1] == 5,
        'scratch_after_group_exit': state['scratch_removal_after_group_exit'] is True,
        'labelled_disposal': state['label_checked'] and not state['present'],
        'durable_failure': result.is_file() and outcome['exit_code'] == 1 and not outcome['durable_parent_result']['successful'],
        'interruption_preserved': result.is_file() and outcome['durable_parent_result'].get('interrupted_by') == 15,
        'reap_recorded': result.is_file() and outcome['durable_parent_result'].get('child_reaped') is True,
    }
    outcome['checks'] = checks
    (output / 'probe-evidence.json').write_text(json.dumps(outcome, indent=2) + '\n')
    print(json.dumps({'subject': args.subject, 'checks': checks, 'successful': all(checks.values())}))
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
