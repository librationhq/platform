"""Finite composition witnesses on one owned, disposable fictional PostgreSQL."""
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import unittest

HERE = Path(__file__).resolve().parent
SUBJECT = HERE.parent
ROOT = SUBJECT.parents[2]
PACKET = SUBJECT.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
for name in tuple(os.environ):
    if name.startswith('SPINE_'):
        del os.environ[name]
os.environ['SPINE_TEST_WORKER'] = '4317'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = ROOT / 'exchange/console-server-composition-2026-09-15/v3/source-manifest.json'
assert sha(manifest) == 'de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de'
m = json.loads(manifest.read_text())
hashes = {str(manifest.relative_to(ROOT)): sha(manifest), str(Path(__file__).relative_to(ROOT)): sha(Path(__file__))}
sources = {}
alias_manifest = ROOT/'exchange/migration-numbering-successor-2026-09-15/historical-inputs.json'
assert sha(alias_manifest) == '3d62e914820005156ac4139f4bd39b0e67e31367e2348a8a41e3488c3e2dc72f'
aliases=json.loads(alias_manifest.read_text())['inputs']
hashes[str(alias_manifest.relative_to(ROOT))]=sha(alias_manifest)
resolved_inputs={}
def historical(name):
    if name in aliases:
        entry=aliases[name];p=ROOT/entry['path']
        assert sha(p)==entry['sha256'],name
        resolved_inputs[name]={'path':entry['path'],'sha256':entry['sha256']}
        return p
    return Path(name) if Path(name).is_absolute() else ROOT/name

for target, entry in m['files'].items():
    path = ROOT / entry['candidate_path']
    assert sha(path) == entry['candidate_sha256'], target
    hashes[entry['candidate_path']] = sha(path)
    sources[target] = path
parents = {}
for name, digest in m['parents'].items():
    assert sha(ROOT / name) == digest, name
    hashes[name] = digest
    parents[name] = json.loads((ROOT / name).read_text())
correction = parents['exchange/correction-audience-anchor-2026-09-15/source-manifest.json']
quarantine = parents['exchange/quarantine-review-binding-2026-09-15/server-v2/source-manifest.json']
for entries in (correction['dependencies'], correction['migration_bootstrap'],
                quarantine['named_inputs'], quarantine['supporting_sources']):
    for name, value in entries.items():
        digest = value['sha256'] if isinstance(value, dict) else value
        path = historical(name)
        assert sha(path) == digest, name
        resolved=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
        if resolved in hashes:
            assert hashes[resolved] == digest, name
        hashes[resolved] = digest


class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        source = sources.get(fullname.replace('.', '/') + '.py')
        return importlib.util.spec_from_file_location(fullname, source) if source else None


if '--candidate' in sys.argv:
    receipt_manifest=ROOT/'exchange/r3-receipt-engagement-2026-09-15/v2/source-manifest.json'
    assert sha(receipt_manifest)=='8e6f7e69a91a5be3f720592b45b4979b5af743831a69e01ad69a53419f909b57'
    receipt=json.loads(receipt_manifest.read_text())
    hashes[str(receipt_manifest.relative_to(ROOT))]=sha(receipt_manifest)
    for target in receipt['own_targets']:
        entry=receipt['files'][target];path=ROOT/entry['candidate_path']
        assert sha(path)==entry['candidate_sha256']
        sources[target]=path;hashes[entry['candidate_path']]=sha(path)
    for target in ('packages/spine/notify/dispatch.py', 'packages/spine/notify/send.py', 'packages/spine/worker.py', 'packages/spine/tests/test_dispatch_recovery.py'):
        candidate = PACKET / 'files' / target
        if candidate.exists():
            sources[target] = candidate
            hashes[str(candidate.relative_to(ROOT))] = sha(candidate)
if '--tests-current-base' in sys.argv:
    target='packages/spine/tests/test_dispatch_recovery.py'
    sources[target]=PACKET/'files'/target
    hashes[str(sources[target].relative_to(ROOT))]=sha(sources[target])
for logical in aliases:
    path=historical(logical)
    hashes[str(path.relative_to(ROOT))]=sha(path)
    if logical.endswith('.py') and logical not in sources: sources[logical]=path
# v2 keeps v1 runtime available for the same regression tests. Historical
# aliases are resolved above; never recreate the renamed live 0124 source.
assert '--candidate' in sys.argv
frozen_manifest = PACKET/'source-manifest.json'
assert sha(frozen_manifest)=='7b42a43a07849c2b615136a21bf7278c9830259f9ca036c6aa31339f056d1291'
hashes[str(frozen_manifest.relative_to(ROOT))]=sha(frozen_manifest)
for logical, entry in json.loads(frozen_manifest.read_text())['files'].items():
    assert sha(ROOT/entry['candidate_path'])==entry['candidate_sha256'],logical
    assert logical in sources and sha(sources[logical])==entry['candidate_sha256'],logical
for logical in ('packages/spine/notify/send.py','packages/spine/tests/test_dispatch_recovery.py'):
    source=SUBJECT.with_name('v2')/'files'/logical
    sources[logical]=source
    hashes[str(source.relative_to(ROOT))]=sha(source)
parent_v2=SUBJECT.with_name('v2')/'source-manifest.json'
assert sha(parent_v2)=='e9efa42a5d27b7007850fa4c8a1fde8c0e53c84b7c65f642572c54c6742d1d4e'
hashes[str(parent_v2.relative_to(ROOT))]=sha(parent_v2)
for logical,entry in json.loads(parent_v2.read_text())['files'].items():
    assert sha(sources[logical])==entry['candidate_sha256'],logical
if '--baseline' not in sys.argv:
    for logical in ('packages/spine/notify/compose.py','packages/spine/notify/send.py','packages/spine/tests/test_dispatch_recovery.py'):
        source=SUBJECT.with_name('v3')/'files'/logical
        sources[logical]=source
        hashes[str(source.relative_to(ROOT))]=sha(source)
logical='packages/spine/tests/test_dispatch_record_isolation.py'
sources[logical]=SUBJECT.with_name('v3')/'files'/logical
hashes[str(sources[logical].relative_to(ROOT))]=sha(sources[logical])


parent_v3=SUBJECT.with_name('v3')/'source-manifest.json'
assert sha(parent_v3)=='1ac241aeb7e1f1386e4e3918cb5fbb77a1f53e25e12660288ab3dd93e17c91a8'
hashes[str(parent_v3.relative_to(ROOT))]=sha(parent_v3)
for logical,entry in json.loads(parent_v3.read_text())['files'].items():
    assert sha(sources[logical])==entry['candidate_sha256'],logical
for logical in ('packages/spine/notify/send.py','packages/spine/tests/test_dispatch_record_isolation.py'):
    source=SUBJECT/'files'/logical
    sources[logical]=source;hashes[str(source.relative_to(ROOT))]=sha(source)

subject_manifest=SUBJECT/'source-manifest.json'
assert sha(subject_manifest)=='5a5d2e1365e1b2bcec88c78819bc1bacdbde43c0f92d7b4e1d08b92283138f34'
hashes[str(subject_manifest.relative_to(ROOT))]=sha(subject_manifest)
for logical,entry in json.loads(subject_manifest.read_text())['files'].items():
    assert sha(sources[logical])==entry['candidate_sha256'],logical

sys.meta_path.insert(0, Overlay())
from packages.spine.tests import db_util

IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME = 'spine-intake-test-pg-4317'
PORT = 9818
LABEL = 'dispatch-recovery-v4-reviewer-two-20260915-4317'
assert db_util.CONTAINER == NAME and db_util.PORT == PORT
db_util.IMAGE = IMAGE
migrations = {Path(n).name: historical(n) for n in correction['migration_bootstrap']}
for target, path in sources.items():
    if target.endswith('.sql'):
        migrations[path.name] = path
db_util.MIGRATIONS = [migrations[n] for n in sorted(migrations)]
assert len(db_util.MIGRATIONS) == (128 if '--candidate' in sys.argv else 127)
for path in db_util.MIGRATIONS:
    assert str(path.relative_to(ROOT)) in hashes


def docker(*args):
    return subprocess.run(['docker', *args], check=True, capture_output=True, text=True)


def present():
    return NAME in docker('ps', '-a', '--format', '{{.Names}}').stdout.splitlines()


if '--child' not in sys.argv:
    assert not present(), 'Assigned worker occupied; refusing to touch it'
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', PORT))
    assert docker('image', 'inspect', IMAGE, '--format', '{{.Id}}').stdout.strip() == IMAGE
owned = False
events = []


def remove():
    global owned
    if not owned:
        return
    assert docker('inspect', '--format', '{{index .Config.Labels "libration.candidate"}}', NAME).stdout.strip() == LABEL
    docker('rm', '-f', '-v', NAME)
    owned = False
    events.append('label-checked removal with volumes')


raw_run = db_util._run


def bounded(*args, **kwargs):
    global owned
    if args[:4] == ('docker', 'rm', '-f', '-v'):
        assert args[4:] == (NAME,)
        remove()
        return subprocess.CompletedProcess(args, 0, b'', b'')
    if args[:3] == ('docker', 'run', '-d'):
        assert not present()
        args = list(args)
        args[3:3] = ['--pull=never', '--memory=1g', '--cpus=2', '--pids-limit=256',
                     '--label', 'libration.candidate=' + LABEL]
        args[args.index('-p') + 1] = f'127.0.0.1:{PORT}:5432'
        result = raw_run(*args, **kwargs)
        if result.returncode == 0:
            owned = True
            events.append('created ' + NAME)
        return result
    return raw_run(*args, **kwargs)


db_util._run = bounded
