#!/usr/bin/env python3
"""Root-owned finite runtime: run exact unittest selectors from a pinned, clean
worktree under one owned worker id, observing the owned container by exact name
every 350 ms, reaping the process group, removing exactly the observed
container(s)/volume(s), and writing a receipt. Derived from the Codex hand's
run-governed-handoff-cut-a-owned.py (2026-09-29); the worktree path and worker id
now come from the release file instead of being hard-coded.

Limits (unchanged): 350 ms exact-name observations are not a universal
resource/descendant/host-loss proof; a stuck Docker daemon is outside the model.
"""
from pathlib import Path
from datetime import datetime, timezone
import subprocess, os, json, time, threading, socket, sys, signal

s = Path(__file__).parent
label = sys.argv[1]; release_path = Path(sys.argv[2]); selectors = sys.argv[3:]
assert release_path.is_relative_to(s) and selectors
release = json.loads(release_path.read_text())
w = Path(release['worktree']); worker = int(release['worker'])
name = f'spine-intake-test-pg-{worker}'; port = 5501 + worker
assert selectors == release['selectors']
head = subprocess.check_output(['git', '-C', str(w), 'rev-parse', 'HEAD'], text=True).strip()
assert head == release['source'], (head, release['source'])
assert not subprocess.check_output(['git', '-C', str(w), 'status', '--porcelain']).strip(), 'worktree dirty'
folder = s / label; folder.mkdir(exist_ok=False)
stamp = lambda: datetime.now(timezone.utc).isoformat()
def run(args): return subprocess.run(args, capture_output=True, text=True, timeout=30)
pre = run(['docker', 'ps', '-a', '--filter', f'name=^/{name}$', '--format', '{{.ID}}']); assert pre.returncode == 0 and not pre.stdout.strip(), pre.stdout
im = run(['docker', 'image', 'inspect', 'pgvector/pgvector:pg18']); assert im.returncode == 0, im.stderr
with socket.socket() as sock: sock.bind(('127.0.0.1', port))
(folder / 'preflight.json').write_text(json.dumps({'at': stamp(), 'name_absent': True, 'port_free': True, 'image': json.loads(im.stdout)[0]['Id'], 'name': name, 'port': port, 'worktree': str(w), 'source': head}, indent=2) + '\n')
owned = {}; stop = threading.Event(); errors = []
def journal(row):
    with (folder / 'observations.jsonl').open('a') as f:
        f.write(json.dumps(row) + '\n'); f.flush(); os.fsync(f.fileno())
def inspect_once():
    r = run(['docker', 'container', 'inspect', name])
    if r.returncode == 0:
        item = json.loads(r.stdout)[0]; cid = item['Id']; volumes = {m['Name'] for m in item.get('Mounts', []) if m.get('Type') == 'volume'}
        if cid not in owned:
            assert item['Name'] == '/' + name
            owned[cid] = {'name': item['Name'], 'created': item['Created'], 'volumes': set()}
            journal({'event': 'first_observation', 'at': stamp(), 'id': cid, 'name': item['Name'], 'created': item['Created'], 'volumes': sorted(volumes)})
        added = volumes - owned[cid]['volumes']
        if added: journal({'event': 'volume_observation', 'at': stamp(), 'id': cid, 'volumes': sorted(added)})
        owned[cid]['volumes'].update(volumes)
    elif 'no such' not in r.stderr.lower(): errors.append(r.stderr); journal({'event': 'observer_error', 'at': stamp(), 'stderr': r.stderr})
def watch():
    while not stop.is_set():
        try: inspect_once()
        except Exception as exc: errors.append(repr(exc)); journal({'event': 'observer_exception', 'error': repr(exc)})
        stop.wait(.35)
env = dict(os.environ, SPINE_TEST_WORKER=str(worker), PYTHONDONTWRITEBYTECODE='1')
argv = ['python3', '-B', '-m', 'unittest', '-v', *selectors]
start = stamp(); tick = time.monotonic()
p = subprocess.Popen(argv, cwd=w, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
t = threading.Thread(target=watch); t.start(); timeout = False
try:
    try: out, err = p.communicate(timeout=release['timeout_seconds'])
    except subprocess.TimeoutExpired:
        timeout = True; os.killpg(p.pid, signal.SIGTERM)
        try: out, err = p.communicate(timeout=10)
        except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); out, err = p.communicate(timeout=10)
finally:
    stop.set(); t.join(35); assert not t.is_alive(); inspect_once()
elapsed = time.monotonic() - tick
try: os.killpg(p.pid, 0); group_gone = False
except ProcessLookupError: group_gone = True
assert group_gone, 'owned process group remains after child return'
(folder / 'stdout.txt').write_text(out); (folder / 'stderr.txt').write_text(err)
serial = lambda: {cid: dict(row, volumes=sorted(row['volumes'])) for cid, row in owned.items()}
receipt = {'started': start, 'child_returncode': p.returncode, 'pid': p.pid, 'reaped': p.poll() is not None, 'timeout': timeout, 'group_gone': group_gone, 'elapsed_seconds': elapsed, 'observed': serial(), 'observer_errors': errors}
(folder / 'pre-cleanup.json').write_text(json.dumps(receipt, indent=2) + '\n')
cleanup = []
for cid, row in owned.items():
    r = run(['docker', 'container', 'inspect', cid])
    if r.returncode == 0:
        item = json.loads(r.stdout)[0]; assert item['Name'] == row['name'] and item['Created'] == row['created']
        row['volumes'].update(m['Name'] for m in item.get('Mounts', []) if m.get('Type') == 'volume')
        removed = run(['docker', 'rm', '-f', '-v', cid]); assert removed.returncode == 0, removed.stderr
    else: assert 'no such' in r.stderr.lower(), r.stderr
    for kind, identity in [('container', cid)] + [('volume', v) for v in sorted(row['volumes'])]:
        check = run(['docker', kind, 'inspect', identity]); absent = check.returncode != 0 and 'no such' in check.stderr.lower()
        cleanup.append({'kind': kind, 'id': identity, 'absent': absent, 'stderr': check.stderr}); assert absent
assert owned, 'No observed runtime container; provenance incomplete'
post = run(['docker', 'ps', '-a', '--filter', f'name=^/{name}$', '--format', '{{.ID}}']); assert post.returncode == 0 and not post.stdout.strip()
with socket.socket() as sock: sock.bind(('127.0.0.1', port))
assert subprocess.check_output(['git', '-C', str(w), 'rev-parse', 'HEAD'], text=True).strip() == head
assert not subprocess.check_output(['git', '-C', str(w), 'status', '--porcelain']).strip()
receipt.update({'source_unchanged': True, 'completed': stamp(), 'argv': argv, 'observed': serial(), 'cleanup': cleanup, 'port_free_after': True, 'head': head, 'worktree': str(w), 'worker': worker, 'limits': '350ms exact-name observations, not universal resource/descendant/host-loss proof'})
(folder / 'result.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps({k: receipt[k] for k in ('started', 'completed', 'child_returncode', 'timeout', 'elapsed_seconds', 'group_gone', 'source_unchanged')}, indent=2))
assert not errors and not timeout
raise SystemExit(p.returncode)
