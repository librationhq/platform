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
ROOT = HERE.parents[2]
PACKET = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
for name in tuple(os.environ):
    if name.startswith('SPINE_'):
        del os.environ[name]
os.environ['SPINE_TEST_WORKER'] = '4318'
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


for logical in aliases:
    path=historical(logical)
    hashes[str(path.relative_to(ROOT))]=sha(path)
    if logical.endswith('.py') and logical not in sources: sources[logical]=path

selected=PACKET/'source-manifest.json'
assert sha(selected)=='a67da42b052d708127f7b3b6846604b81248b11411f7042677561179e5a17ef8'
hashes[str(selected.relative_to(ROOT))]=sha(selected)
for logical,entry in json.loads(selected.read_text())['files'].items():
    path=ROOT/entry['candidate_path'];assert sha(path)==entry['candidate_sha256'],logical
    sources[logical]=path;hashes[str(path.relative_to(ROOT))]=sha(path)
for logical,digest in json.loads(selected.read_text()).get('named_supporting_inputs',{}).items():
    assert sha(ROOT/logical)==digest;hashes[logical]=digest
final=json.loads(selected.read_text())
assert '--baseline' not in sys.argv, 'This independent run uses frozen candidate only'
if '--baseline' in sys.argv:
    logical='packages/spine/api/console_api.py';source=PACKET/'originals'/logical
    assert sha(source)==json.loads(selected.read_text())['files'][logical]['original_sha256']
    sources[logical]=source;hashes[str(source.relative_to(ROOT))]=sha(source)
sys.meta_path.insert(0, Overlay())
from packages.spine.tests import db_util

IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME = 'spine-intake-test-pg-4318'
PORT = 9819
LABEL = 'holds-freeze-integration-review-one-20260915-4318'
assert db_util.CONTAINER == NAME and db_util.PORT == PORT
db_util.IMAGE = IMAGE
migrations = {Path(n).name: historical(n) for n in correction['migration_bootstrap']}
for target, path in sources.items():
    if target.endswith('.sql'):
        migrations[path.name] = path
db_util.MIGRATIONS = [migrations[n] for n in sorted(migrations)]
assert len(db_util.MIGRATIONS) == 127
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
    if args[:3] == ('docker', 'exec', NAME) and 'pg_isready' in args:
        args = list(args)
        args[args.index('pg_isready') + 1:args.index('pg_isready') + 1] = ['-h', '127.0.0.1']
    return raw_run(*args, **kwargs)


db_util._run = bounded
