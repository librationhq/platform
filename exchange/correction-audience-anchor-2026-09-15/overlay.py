"""Exact 38-source predecessor overlay; no product writes."""
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'exchange/terminal-hold-invariants-2026-09-15/state-candidate'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
os.environ['SPINE_TEST_WORKER'] = '4308'

def install():
    raw = (BASE / 'source-manifest.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == 'c7cfbd5115b9b2b1df9042c5fda0e3bdf32c8698800ce8b8645b243df53a79a8'
    assert hashlib.sha256((BASE / 'candidate.patch').read_bytes()).hexdigest() == 'c4462c1c07093cafbb37168a7429b30b2032e0804751b1aa72b5e1c05b609adb'
    manifest = json.loads(raw)
    sources = {}
    for name, item in manifest['files'].items():
        path = ROOT / item['candidate_path']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item['candidate_sha256'], name
        sources[name] = path
    assert len(sources) == 38
    class Overlay(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path=None, target=None):
            source = sources.get(fullname.replace('.', '/') + '.py')
            return importlib.util.spec_from_file_location(fullname, source) if source else None
    sys.meta_path.insert(0, Overlay())
    from packages.spine.tests import db_util
    migrations = {}
    for name, digest in manifest['migration_bootstrap'].items():
        path = ROOT / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
        migrations[path.name] = path
    for name, path in sources.items():
        if name.endswith('.sql'):
            migrations[path.name] = path
    db_util.MIGRATIONS = [migrations[name] for name in sorted(migrations)]
    return sources
