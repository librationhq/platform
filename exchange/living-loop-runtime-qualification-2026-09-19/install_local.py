"""Execute the independently reviewed offline plan in its new scratch only."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLAN_SHA = '8d90867c35a53867f87e739ebaa7f6de01e82cbb551f6801739262af494c0273'


def verify(item):
    path = ROOT / item['path']
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != item['sha256'] or len(data) != item['bytes']:
        raise RuntimeError('Installation input changed: ' + str(path))


def main():
    source = (HERE / 'INSTALL-PLAN.json').read_bytes()
    if hashlib.sha256(source).hexdigest() != PLAN_SHA:
        raise RuntimeError('Installation plan changed.')
    plan = json.loads(source)
    if not (HERE / 'INSTALL-REVIEW.md').is_file():
        raise RuntimeError('Independent installation review is absent.')
    scratch = Path(plan['scratch'])
    if Path(plan['new_venv']).exists():
        raise RuntimeError('The new environment already exists; do not reuse it.')
    inputs = [plan['python'], plan['staged_manifest'], plan['requirements'],
              plan['prior_runtime_read_only'], *plan['packages'],
              *[v for v in plan['installer_seed'].values() if isinstance(v, dict)]]
    for item in inputs:
        verify(item)
    commands = plan['commands_for_root_after_independent_review']
    Path(commands['environment']['TMPDIR']).mkdir(exist_ok=False)
    record = {'plan_sha256': PLAN_SHA, 'commands': [], 'passed': False}
    try:
        for label in ('create_venv', 'install'):
            started = time.monotonic()
            with (HERE / (label + '.txt')).open('xb') as output:
                process = subprocess.Popen(commands[label + '_argv'], stdin=subprocess.DEVNULL,
                    stdout=output, stderr=subprocess.STDOUT, cwd=scratch,
                    env=commands['environment'], start_new_session=True)
                timed_out = False
                try:
                    process.wait(timeout=commands['timeouts_seconds'][label])
                except subprocess.TimeoutExpired:
                    timed_out = True
                finally:
                    if process.poll() is None:
                        try:
                            os.killpg(process.pid, signal.SIGTERM)
                        except ProcessLookupError:
                            pass
                        try:
                            process.wait(timeout=3)
                        except subprocess.TimeoutExpired:
                            try:
                                os.killpg(process.pid, signal.SIGKILL)
                            except ProcessLookupError:
                                pass
                    process.wait(timeout=5)
            record['commands'].append({'name': label, 'argv': commands[label + '_argv'],
                'environment': commands['environment'], 'returncode': process.returncode,
                'timed_out': timed_out, 'reaped': process.returncode is not None,
                'seconds': time.monotonic() - started,
                'output_sha256': hashlib.sha256((HERE / (label + '.txt')).read_bytes()).hexdigest()})
            if timed_out or process.returncode:
                raise RuntimeError(label + ' did not complete successfully.')
        for item in inputs:
            verify(item)
        record['passed'] = True
    except BaseException as exc:
        record['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        (HERE / 'INSTALL-RESULT.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record))
    return 0 if record['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
