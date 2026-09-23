"""Restore the purged living-loop runtime, byte-identical to RUNTIME-v2, from local verified wheels only.

Runs only with the plan's and its independent review's sha256 passed on the command line. Nothing is deleted:
the purged remnant is renamed aside. No network: pip runs --no-index from the staged local wheels. PASSED only
if both commands succeed and the whole RUNTIME-v2 closure (files, wheels, installation and host evidence,
interpreter) hashes exactly as recorded. Anything else is FAILED: preserve the state, do not use the runtime.
"""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLAN = HERE / 'RESTORATION-PLAN.json'
RESULT = HERE / 'RESTORATION-RESULT.json'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pinned(item):
    """Bytes of a pinned input, or a refusal. Relative paths resolve against the repository root."""
    data = (ROOT / item['path']).read_bytes()
    if sha(data) != item['sha256'] or len(data) != item['bytes']:
        raise RuntimeError('Pinned input changed: ' + item['path'])
    return data


def drift(items):
    changed = []
    for item in items:
        try:
            observed = sha(Path(item['path']).read_bytes())
        except OSError as exc:
            observed = type(exc).__name__
        if observed != item['sha256']:
            changed.append({'path': item['path'], 'expected': item['sha256'], 'observed': observed})
    return changed


def run(label, argv, env, timeout, cwd):
    """One bounded child in its own process group, closed stdin, output to an exclusive file."""
    started, timed_out = time.monotonic(), False
    with (HERE / (label + '.txt')).open('xb') as output:
        process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT,
                                   cwd=cwd, env=env, start_new_session=True)
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
        finally:
            if process.poll() is None:
                for sig, wait in ((signal.SIGTERM, 3), (signal.SIGKILL, 5)):
                    try:
                        os.killpg(process.pid, sig)
                    except ProcessLookupError:
                        break
                    try:
                        process.wait(timeout=wait)
                        break
                    except subprocess.TimeoutExpired:
                        continue
    return {'name': label, 'argv': argv, 'returncode': process.returncode, 'timed_out': timed_out,
            'reaped': process.returncode is not None, 'seconds': time.monotonic() - started,
            'output_sha256': sha((HERE / (label + '.txt')).read_bytes())}


def main():
    args = sys.argv[1:]
    if len(args) != 4 or args[0] != '--plan-sha' or args[2] != '--review-sha':
        raise SystemExit('Usage: restore.py --plan-sha <sha256> --review-sha <sha256>')
    plan_raw = PLAN.read_bytes()
    if sha(plan_raw) != args[1]:
        raise SystemExit('The restoration plan is not the one named on the command line.')
    plan = json.loads(plan_raw)
    if sha(Path(__file__).read_bytes()) != plan['executor']['sha256']:
        raise SystemExit('This executor is not the one the plan names.')
    if RESULT.exists() or any((HERE / (label + '.txt')).exists() for label in ('create_venv', 'install')):
        raise SystemExit('A restoration result already exists; a new attempt needs a new packet.')
    review = HERE / plan['review_file']
    if not review.is_file() or sha(review.read_bytes()) != args[3]:
        raise SystemExit('The independent review is absent or not the one named on the command line.')
    record = {'plan_sha256': args[1], 'review_sha256': args[3], 'commands': [], 'passed': False}
    try:
        # 1. Every input is exactly what the reviewed plan names.
        install_plan = json.loads(pinned(plan['install_plan']))
        manifest = json.loads(pinned(plan['runtime_manifest']))
        for key in ('staged_manifest', 'requirements'):
            pinned(plan[key])
        for item in (plan['interpreter'], plan['pip_seed']):
            if drift([item]):
                raise RuntimeError('Interpreter or bundled pip changed: ' + item['path'])
        commands = install_plan['commands_for_root_after_independent_review']
        requirements = str((ROOT / plan['requirements']['path']).resolve())
        if (plan['create_venv_argv'] != commands['create_venv_argv']
                or plan['install_argv'][:-1] != commands['install_argv'][:-1]
                or plan['install_argv'][-1] != requirements
                or plan['environment'] != commands['environment']
                or plan['timeouts_seconds'] != commands['timeouts_seconds']
                or plan['target'] != install_plan['scratch']):
            raise RuntimeError('The restoration no longer mirrors the reviewed original installation.')
        target, remnant = Path(plan['target']), Path(plan['remnant_destination'])
        # 2. The purged remnant is inventoried, then renamed aside — never deleted.
        if remnant.exists() or remnant.is_symlink():
            raise RuntimeError('The remnant destination already exists.')
        if target.is_symlink():
            raise RuntimeError('The target is a symlink.')
        if target.exists():
            record['remnant_inventory'] = sorted(
                str(p.relative_to(target)) + ('/' if p.is_dir() else '') for p in target.rglob('*'))
            os.rename(target, remnant)
            record['remnant_renamed_to'] = str(remnant)
        # 3. Fresh scratch; the sixteen wheels copied from their verified local sources.
        target.mkdir(mode=0o700)
        (target / 'wheels').mkdir()
        Path(plan['environment']['TMPDIR']).mkdir()
        for wheel in plan['wheel_sources']:
            data = Path(wheel['source']).read_bytes()
            if sha(data) != wheel['sha256'] or len(data) != wheel['bytes']:
                raise RuntimeError('A cached wheel changed: ' + wheel['filename'])
            with (target / 'wheels' / wheel['filename']).open('xb') as out:
                out.write(data)
        # 4. The two reviewed commands, verbatim.
        for label, argv in (('create_venv', plan['create_venv_argv']), ('install', plan['install_argv'])):
            entry = run(label, argv, plan['environment'], plan['timeouts_seconds'][label], plan['target'])
            record['commands'].append(entry)
            if entry['timed_out'] or entry['returncode']:
                raise RuntimeError(label + ' did not complete successfully.')
        # 5. Byte identity over the whole RUNTIME-v2 closure.
        closure = (manifest['files'] + manifest['wheels'] + manifest['installation_evidence']
                   + manifest['host_system']['evidence'] + [manifest['python']])
        record['closure_count'] = len(closure)
        record['drift'] = drift(closure)
        record['passed'] = not record['drift']
    except BaseException as exc:
        record['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        with RESULT.open('x') as out:
            out.write(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record.get(k) for k in ('passed', 'error', 'closure_count')}))
    return 0 if record['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
