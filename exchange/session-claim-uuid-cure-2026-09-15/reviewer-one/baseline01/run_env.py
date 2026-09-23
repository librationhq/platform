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

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[1]
PACKET = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
for name in tuple(os.environ):
    if name.startswith('SPINE_'):
        del os.environ[name]
os.environ['SPINE_TEST_WORKER'] = '4316'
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

session_manifest=ROOT/'exchange/tenant-session-integration-2026-09-15/v2/source-manifest.json'
assert sha(session_manifest)=='e0889aae147e2b16f4d4974a10c5d6649a2dae3e015bb40b8ffef256a8e68e06'
hashes[str(session_manifest.relative_to(ROOT))]=sha(session_manifest)
for logical,entry in json.loads(session_manifest.read_text())['files'].items():
    source=ROOT/entry['candidate_path']
    assert sha(source)==entry['candidate_sha256'],logical
    sources[logical]=source;hashes[str(source.relative_to(ROOT))]=sha(source)
if '--candidate' in sys.argv:
    logical='packages/spine/api/session.py'
    sources[logical]=HERE/'files'/logical
    hashes[str(sources[logical].relative_to(ROOT))]=sha(sources[logical])
logical='packages/spine/tests/test_session_claim_uuid.py'
sources[logical]=HERE/'files'/logical
hashes[str(sources[logical].relative_to(ROOT))]=sha(sources[logical])
final_manifest=HERE/'source-manifest.json'
assert sha(final_manifest)=='3d892b17e7840cd252c744a29bfb51bf85dfb848a88d06c527da18415a3e1e7a'
final=json.loads(final_manifest.read_text())
for logical,entry in final['files'].items():
    if logical=='packages/spine/api/session.py' and '--candidate' not in sys.argv:continue
    assert sources[logical]==ROOT/entry['candidate_path'],logical
    assert sha(sources[logical])==entry['candidate_sha256'],logical
hashes[str(final_manifest.relative_to(ROOT))]=sha(final_manifest)
sys.meta_path.insert(0, Overlay())
from packages.spine.tests import db_util

IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME = 'spine-intake-test-pg-4316'
PORT = 9817
LABEL = 'session-uuid-review-one-20260915-4316'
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
