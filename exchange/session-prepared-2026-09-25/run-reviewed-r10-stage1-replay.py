*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""PR54 external observation for one development replay; not Stage2 source."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import socket
import subprocess
import sys
import threading
import time

S = Path(__file__).parent
W = Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform')
HEAD = '25b48aef2bdf9ff39e5f97ef9dab211c354ff136'
OUT = S / 'reviewed-r10-stage1-replay'
JOURNAL = S / 'reviewed-r10-stage1-replay-resources.jsonl'
CLOSURE = S / 'reviewed-r10-stage1-replay-closure.json'
NAMES = ['spine-intake-test-pg-7020', 'spine-intake-test-pg']
PORTS = [12521, 5501]

def git(*args):
    return subprocess.check_output(['git', '-C', str(W), *args], text=True).strip()

def docker(*args):
    return subprocess.run(['docker', *args], capture_output=True, text=True, timeout=30)

def inspect_names(names):
    p = docker('container', 'inspect', *names)
    if p.returncode:
        assert p.stderr.strip() and all('no such' in line.lower() for line in p.stderr.splitlines() if line.strip()), p.stderr
    return json.loads(p.stdout or '[]')

def free_ports():
    for port in PORTS:
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', port))

assert git('rev-parse', 'HEAD') == HEAD and not git('status', '--porcelain')
assert not OUT.exists() and not JOURNAL.exists() and not CLOSURE.exists()
# This marker is authored only after the parent has read the whole final door.
release = json.loads((S / 'integration-r10-replay-release.json').read_text())
assert release['source'] == HEAD and release['allow_development_replay'] is True
assert hashlib.sha256(Path(release['door_path']).read_bytes()).hexdigest() == release['door_sha256']
oracle = json.loads((S / 'reviewed-local-integration-r10-closure.json').read_text())
assert oracle['source'] == HEAD and oracle['oracle_exit'] == 0
assert oracle['source_clean'] and not oracle['errors'] and all(r['absent'] for r in oracle['closures'])
old_names = ['spine-intake-test-pg' + (f'-{n}' if n else '') for n in [0, *range(1, 7), 7000]] + ['spine-scratch-pg']
assert not inspect_names(old_names) and not inspect_names(NAMES)
free_ports()
assert not (W / 'web/node_modules').exists() and not (W / 'web/node_modules').is_symlink()
context = docker('context', 'show')
assert context.returncode == 0
observed = {}
errors = []
stop = threading.Event()
lock = threading.Lock()

def append(row):
    with lock:
        with JOURNAL.open('a') as f:
            f.write(json.dumps(row) + '\n')
            f.flush()
            os.fsync(f.fileno())

append({'event': 'reserved', 'time': datetime.now(timezone.utc).isoformat(),
        'source': HEAD, 'names': NAMES, 'ports': PORTS,
        'docker_context': context.stdout.strip(), 'python': sys.version,
        'limits': 'cooperative reservation and exact-name external 350ms polling; no universal descendant, missed-resource or host-loss guarantee'})

def observe():
    for d in inspect_names(NAMES):
        if d['Id'] not in observed:
            row = {'event': 'acquired', 'id': d['Id'], 'name': d['Name'],
                   'created': d['Created'],
                   'volumes': [m['Name'] for m in d['Mounts'] if m['Type'] == 'volume']}
            observed[d['Id']] = row
            append(row)

def monitor():
    while not stop.is_set():
        try:
            observe()
        except Exception as e:
            errors.append(repr(e))
            append({'event': 'observer_error', 'error': repr(e)})
        stop.wait(.35)

argv = [sys.executable, str(W / 'tools/stranger.py'), 'replay',
        '--output', str(OUT), '--reserved-worker', '7020', '--timeout', '1800']
# The unchanged supervisor further restricts its child's environment.
env = {k: os.environ[k] for k in ('PATH', 'HOME', 'TMPDIR', 'DOCKER_HOST', 'DOCKER_CONTEXT', 'DOCKER_CONFIG') if k in os.environ}
env['PYTHONDONTWRITEBYTECODE'] = '1'
thread = threading.Thread(target=monitor)
thread.start()
result = None
started = time.monotonic()
print('Exact development replay source', HEAD, '; reserved worker7020 and legacy0 detection boundary; oracle resources closed.', flush=True)
try:
    result = subprocess.run(argv, cwd=W, env=env)
finally:
    stop.set()
    thread.join()
    observe()
    closures = []
    if result is not None:
        for identity, row in observed.items():
            p = docker('container', 'inspect', identity)
            if p.returncode == 0:
                d = json.loads(p.stdout)[0]
                assert d['Name'] == row['name'] and d['Created'] == row['created']
                r = docker('rm', '-f', '-v', identity)
                assert r.returncode == 0, r.stderr
            else:
                assert 'no such' in p.stderr.lower(), p.stderr
            for kind, value in [('container', identity)] + [('volume', v) for v in row['volumes']]:
                p = docker(kind, 'inspect', value)
                absent = p.returncode != 0 and 'no such' in p.stderr.lower()
                closures.append({'type': kind, 'id': value, 'absent': absent, 'stderr': p.stderr})
                assert absent, (kind, value, p.stderr)
        assert not inspect_names(NAMES)
        free_ports()
    else:
        errors.append('outer invocation interrupted; descendant and resource closure not inferred')
    final = {'source': HEAD, 'argv': argv, 'replay_exit': None if result is None else result.returncode,
             'elapsed_seconds': time.monotonic() - started,
             'observed': list(observed.values()), 'closures': closures, 'errors': errors,
             'source_clean': not git('status', '--porcelain'),
             'observed_resource_closure': result is not None and not errors and all(r['absent'] for r in closures),
             'descendant_closure': 'unmeasured', 'ceremony_complete': False,
             'finished': datetime.now(timezone.utc).isoformat()}
    CLOSURE.write_text(json.dumps(final, indent=2) + '\n')
    append({'event': 'closed', 'replay_exit': final['replay_exit'],
            'observed_containers': len(observed), 'errors': errors})
    print('Observed resources', len(observed), '; errors', len(errors), '; source clean', final['source_clean'], flush=True)
if errors:
    raise SystemExit(2)
raise SystemExit(result.returncode)
