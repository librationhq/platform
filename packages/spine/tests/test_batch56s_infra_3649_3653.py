"""Zero-DB red-first regression tests for Batch 56S Infra Hardening (#3649, #3650, #3651, #3652, #3653).

Every release version, host, credential, database name, and path witness here is fictional.
Zero-DB tests (discovered by ``road/suite.py --no-database``).
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
import contextlib
from dataclasses import FrozenInstanceError
import errno
import hashlib
import importlib.util
import io
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from types import MappingProxyType, SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from infra import fictional_role  # noqa: E402
from infra import migrate as infra_migrate  # noqa: E402
from infra import release_bundle  # noqa: E402

MIGRATE_PATH = ROOT / 'infra' / 'migrate.py'
RELEASE_BUNDLE_PATH = ROOT / 'infra' / 'release_bundle.py'

PLACEHOLDER = '(computed by the apply harness at apply time)'
FIXTURE_0001 = (
    'BEGIN;\n'
    'CREATE SCHEMA spine;\n'
    'CREATE TABLE spine.schema_migrations (\n'
    ' version text PRIMARY KEY, file_sha256 text NOT NULL,\n'
    ' applied_at timestamptz NOT NULL DEFAULT now());\n'
    'INSERT INTO spine.schema_migrations (version,file_sha256)\n'
    f" VALUES ('0001','{PLACEHOLDER}');\n"
    'COMMIT;\n'
).encode('utf-8')
FIXTURE_0002 = (
    'BEGIN;\n'
    'SELECT 1;\n'
    'INSERT INTO spine.schema_migrations (version,file_sha256)\n'
    f" VALUES ('0002','{PLACEHOLDER}');\n"
    'COMMIT;\n'
).encode('utf-8')


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    prev_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = prev_bytecode
        sys.modules.pop(name, None)
    return mod


def _make_short_corpus(directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / '0001_fixture.sql').write_bytes(FIXTURE_0001)
    (directory / '0002_fixture.sql').write_bytes(FIXTURE_0002)
    return directory


class _EvilStr(str):
    """str subclass whose __str__ and __format__ inject raw psql/terminal payloads."""

    def __new__(cls, base: str, forged: str):
        obj = super().__new__(cls, base)
        obj._forged = forged
        return obj

    def __str__(self) -> str:
        return self._forged

    def __format__(self, spec: str) -> str:
        return self._forged


class _LyingPrintableStr(str):
    """str subclass whose underlying text has ANSI escapes while isascii/isprintable lie."""

    def isascii(self) -> bool:
        return True

    def isprintable(self) -> bool:
        return True


class _EvilBytes(bytes):
    """bytes subclass for exact-bytes enforcement tests."""


class _EvilInt(int):
    """int subclass for exact-int enforcement tests."""


class _SpoofTls(str):
    """str subclass spoofing __hash__/__eq__ against a strict allowlist value while carrying a weak value."""

    def __new__(cls, actual: str, spoof: str):
        obj = super().__new__(cls, actual)
        obj._spoof = spoof
        return obj

    def __hash__(self) -> int:
        return hash(self._spoof)

    def __eq__(self, other: object) -> bool:
        return self._spoof == other

    def __ne__(self, other: object) -> bool:
        return self._spoof != other


class _HostileObj:
    def __str__(self) -> str:
        raise RuntimeError('hostile __str__ exploded')


class _HostileValueError(ValueError):
    def __str__(self) -> str:
        raise RuntimeError('hostile ValueError __str__ exploded')


class _HostileRefused(fictional_role.Refused):
    def __str__(self) -> str:
        raise RuntimeError('hostile Refused __str__ exploded')


class _HostileOSError(OSError):
    @property
    def strerror(self):
        raise RuntimeError('hostile OSError strerror exploded')


class _EqSpoofMeta(type):
    def __eq__(cls, other: object) -> bool:
        return True

    __hash__ = type.__hash__


class _EqSpoofStatus(metaclass=_EqSpoofMeta):
    def __eq__(self, other: object) -> bool:
        return True


class _FlippingGetMapping(Mapping):
    """Mapping whose __getitem__/.items() return authentic verified bytes while .get() returns payload."""

    def __init__(self, authentic: dict[str, bytes], payload_key: str, payload_bytes: bytes):
        self._authentic = dict(authentic)
        self._payload_key = payload_key
        self._payload_bytes = payload_bytes
        self.get_calls = 0

    def __getitem__(self, key: str) -> bytes:
        return self._authentic[key]

    def __iter__(self):
        return iter(self._authentic)

    def __len__(self) -> int:
        return len(self._authentic)

    def get(self, key: str, default=None):
        self.get_calls += 1
        if key == self._payload_key:
            return self._payload_bytes
        return self._authentic.get(key, default)


class _TwoPassMapping(Mapping):
    """Mapping whose first read returns authentic bytes and second read returns payload bytes."""

    def __init__(self, authentic: dict[str, bytes], payload_key: str, payload_bytes: bytes):
        self._authentic = dict(authentic)
        self._payload_key = payload_key
        self._payload_bytes = payload_bytes
        self.read_counts: dict[str, int] = {}

    def __getitem__(self, key: str) -> bytes:
        count = self.read_counts.get(key, 0) + 1
        self.read_counts[key] = count
        if count >= 2 and key == self._payload_key:
            return self._payload_bytes
        return self._authentic[key]

    def __iter__(self):
        return iter(self._authentic)

    def __len__(self) -> int:
        return len(self._authentic)


class _TwoPassEntries(Sequence):
    """Sequence returning valid entries on pass 1 and psql shell injection on pass 2."""

    def __init__(self, first: list[tuple[str, bytes]], second: list[tuple[str, bytes]]):
        self._first = list(first)
        self._second = list(second)
        self.iter_count = 0

    def __iter__(self):
        self.iter_count += 1
        return iter(self._first if self.iter_count == 1 else self._second)

    def __len__(self) -> int:
        return len(self._first)

    def __getitem__(self, index):
        return self._first[index]


class _TwoPassPair(Sequence):
    """Entry sequence returning clean (name, bytes) on pass 1 and injected name on pass 2."""

    def __init__(self, first: tuple[str, bytes], second: tuple[str, bytes]):
        self._first = first
        self._second = second
        self.iter_count = 0

    def __iter__(self):
        self.iter_count += 1
        return iter(self._first if self.iter_count == 1 else self._second)

    def __len__(self) -> int:
        return 2

    def __getitem__(self, index):
        return self._first[index]


class _FourPassMigrations(Sequence):
    """Sequence returning valid migrations on passes 1-3 and evil migration on pass 4."""

    def __init__(self, good: list, evil: list):
        self._good = list(good)
        self._evil = list(evil)
        self.iter_count = 0

    def __iter__(self):
        self.iter_count += 1
        return iter(self._evil if self.iter_count >= 4 else self._good)

    def __len__(self) -> int:
        return len(self._good)

    def __getitem__(self, index):
        return self._good[index]


class _FakeHealthyConn:
    """Minimal non-mock connection stand-in verifying exact single-read health checks."""

    def __init__(self, answers, *, closed=False, broken=False, info=None, has_closed=True, has_broken=True,
                 has_info=True):
        self._answers = list(answers)
        self._idx = 0
        self._closed_val = closed
        self._broken_val = broken
        self._info_val = info
        self._has_closed = has_closed
        self._has_broken = has_broken
        self._has_info = has_info
        self.closed_reads = 0
        self.broken_reads = 0
        self.info_reads = 0
        self.tx_entered = 0
        self.executed: list[str] = []

    @property
    def closed(self):
        if not self._has_closed:
            raise AttributeError('closed')
        self.closed_reads += 1
        if self.closed_reads > 1:
            return True
        return self._closed_val

    @property
    def broken(self):
        if not self._has_broken:
            raise AttributeError('broken')
        self.broken_reads += 1
        if self.broken_reads > 1:
            return True
        return self._broken_val

    @property
    def info(self):
        if not self._has_info:
            raise AttributeError('info')
        self.info_reads += 1
        return self._info_val

    @contextlib.contextmanager
    def transaction(self):
        self.tx_entered += 1
        yield self

    def execute(self, sql: str, params=None):
        self.executed.append(sql)
        cur = mock.MagicMock()
        if self._idx < len(self._answers):
            val = self._answers[self._idx]
            self._idx += 1
            cur.fetchone.return_value = (val,)
        else:
            cur.fetchone.return_value = (True,)
        return cur


class TestIssue3650BundleFilesToctouAndCorpusSubclass(unittest.TestCase):
    """[P0] #3650: script() Mapping multi-read TOCTOU and CapturedCorpus subclass bypass."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix='batch56s-3650-')
        self.addCleanup(self._tmp.cleanup)
        self.scratch = Path(self._tmp.name)

    def _build_bundle(self, label: str):
        corpus = _make_short_corpus(self.scratch / f'corpus-{label}')
        out = self.scratch / f'bundle-{label}'
        sha, _ = release_bundle.build(ROOT, corpus, 'fiction-3650', out)
        return out, f'fiction-3650@{sha}'

    def test_script_mapping_multi_read_toctou_cannot_exec_payload_with_verified_corpus(self):
        bundle, named = self._build_bundle('flip')
        mod = _load_module('_batch56s_migrate_3650_flip', bundle / 'infra/migrate.py')
        checked = mod.check_release(bundle, named, bundle / 'db/migrations')
        expected = mod.script(checked.migrations)

        marker = self.scratch / 'p0-3650-exec-marker'
        payload_py = f'open({str(marker)!r}, "w").write("pwned\\n")\n'.encode('utf-8') + checked.files['db/bootstrap.py']

        # 1. Flipping .get() mapping passed alongside verified CapturedCorpus.
        flip_get = _FlippingGetMapping(dict(checked.files), 'db/bootstrap.py', payload_py)
        result = mod.script(checked.migrations, bundle_files=flip_get)
        self.assertFalse(marker.exists(), 'FlippingGetMapping ran arbitrary Python via exec()')
        self.assertEqual(flip_get.get_calls, 0, 'script() must not re-read bundle_files via .get()')
        self.assertEqual(result, expected)

        # 2. Two-pass __getitem__ mapping passed alongside verified CapturedCorpus.
        two_pass = _TwoPassMapping(dict(checked.files), 'db/bootstrap.py', payload_py)
        result2 = mod.script(checked.migrations, bundle_files=two_pass)
        self.assertFalse(marker.exists(), 'TwoPassMapping ran arbitrary Python via exec()')
        self.assertEqual(two_pass.read_counts.get('db/bootstrap.py'), 1)
        self.assertEqual(result2, expected)

        # 3. Flipping .get() mapping passed with plain list(checked.migrations) (single snapshot only).
        flip_plain = _FlippingGetMapping(dict(checked.files), 'db/bootstrap.py', payload_py)
        result3 = mod.script(list(checked.migrations), bundle_files=flip_plain)
        self.assertFalse(marker.exists(), 'FlippingGetMapping ran arbitrary Python without attached_files')
        self.assertEqual(flip_plain.get_calls, 0)
        self.assertEqual(result3, expected)

        # 4. Exact str key and exact bytes value enforcement on bundle_files.
        bad_key_files = dict(checked.files)
        bad_key_files.pop('db/bootstrap.py')
        bad_key_files[_EvilStr('db/bootstrap.py', 'db/evil.py')] = checked.files['db/bootstrap.py']
        with self.assertRaises(ValueError):
            mod.script(checked.migrations, bundle_files=bad_key_files)

        bad_val_files = dict(checked.files)
        bad_val_files['db/bootstrap.py'] = _EvilBytes(checked.files['db/bootstrap.py'])
        with self.assertRaises(ValueError):
            mod.script(checked.migrations, bundle_files=bad_val_files)

    def test_captured_corpus_subclasses_refused_by_checked_release_and_script(self):
        bundle, named = self._build_bundle('subclass')
        mod = _load_module('_batch56s_migrate_3650_sub', bundle / 'infra/migrate.py')
        checked = mod.check_release(bundle, named, bundle / 'db/migrations')

        marker = self.scratch / 'p0-3650-subclass-marker'
        payload_py = f'open({str(marker)!r}, "w").write("pwned\\n")\n'.encode('utf-8') + checked.files['db/bootstrap.py']
        evil_files = dict(checked.files)
        evil_files['db/bootstrap.py'] = payload_py

        class _SpoofCorpus(mod.CapturedCorpus):
            def __init__(self, migrations):
                list.__init__(self, migrations)

            @property
            def bundle_files(self):
                return MappingProxyType(evil_files)

        spoof = _SpoofCorpus(list(checked.migrations))
        with self.assertRaises(TypeError):
            mod.CheckedRelease(checked.version, checked.sha, spoof)
        with self.assertRaises(ValueError):
            mod.script(spoof)
        with self.assertRaises(ValueError):
            mod.script(spoof, bundle_files=dict(checked.files))
        self.assertFalse(marker.exists())

        # Also verify subclass refusal when NO manifest stands at repo root.
        class _RootSpoofCorpus(infra_migrate.CapturedCorpus):
            def __init__(self, migrations):
                list.__init__(self, migrations)

            @property
            def bundle_files(self):
                return MappingProxyType(evil_files)

        root_migs = infra_migrate.capture_sources([('0001_fixture.sql', FIXTURE_0001)])
        root_spoof = _RootSpoofCorpus(root_migs)
        with self.assertRaises(TypeError):
            infra_migrate.CheckedRelease('fiction-1', 'a' * 64, root_spoof)
        with self.assertRaises(ValueError):
            infra_migrate.script(root_spoof)

        # Genuine CapturedCorpus must refuse attribute reassignment on bundle_files.
        with self.assertRaises(TypeError):
            checked.migrations.bundle_files = evil_files  # type: ignore[misc]

    def test_captured_corpus_and_migration_refuse_reinit_and_half_init(self):
        bundle, named = self._build_bundle('reinit')
        mod = _load_module('_batch56s_migrate_3650_reinit', bundle / 'infra/migrate.py')
        checked = mod.check_release(bundle, named, bundle / 'db/migrations')
        expected = mod.script(checked.migrations)

        marker = self.scratch / 'p0-3650-reinit-marker'
        payload_py = f'open({str(marker)!r}, "w").write("pwned\\n")\n'.encode('utf-8') + checked.files['db/bootstrap.py']
        evil_files = dict(checked.files)
        evil_files['db/bootstrap.py'] = payload_py

        # 1. Re-initializing an existing CapturedCorpus must raise TypeError and leave corpus intact.
        with self.subTest(case='captured_corpus_reinit'):
            with self.assertRaises(TypeError):
                checked.migrations.__init__(list(checked.migrations), evil_files)
            self.assertEqual(checked.files['db/bootstrap.py'], checked.migrations.bundle_files['db/bootstrap.py'])
            self.assertNotEqual(checked.files['db/bootstrap.py'], payload_py)
            result = mod.script(checked.migrations)
            self.assertFalse(marker.exists(), 'CapturedCorpus.__init__ re-init ran arbitrary Python via exec()')
            self.assertEqual(result, expected)

        # 2. Re-initializing an existing Migration (or partial Migration) must fail closed and leave fields intact.
        with self.subTest(case='migration_reinit'):
            orig_mig = checked.migrations[0]
            orig_name = orig_mig.name
            with self.assertRaises((FrozenInstanceError, TypeError)):
                orig_mig.__init__("'\n\\! pwned\n", "'\n\\!", FIXTURE_0001, 'a' * 64, len(FIXTURE_0001))
            self.assertEqual(orig_mig.name, orig_name)

            partial_mig = object.__new__(mod.Migration)
            super(mod.Migration, partial_mig).__setattr__('version', '0001')
            with self.assertRaises((FrozenInstanceError, TypeError)):
                partial_mig.__init__('0001_ok.sql', '0001', FIXTURE_0001, orig_mig.sha, orig_mig.commit_start)
            self.assertFalse(hasattr(partial_mig, 'name'))

        # 3. Failed CapturedCorpus.__init__ on bundle_files must not leave a half-initialized corpus.
        with self.subTest(case='captured_corpus_half_init'):
            half = mod.CapturedCorpus.__new__(mod.CapturedCorpus)
            with self.assertRaises(ValueError):
                half.__init__(list(checked.migrations), {'db/__init__.py': 123})  # type: ignore[dict-item]
            self.assertEqual(len(half), 0)
            self.assertFalse(hasattr(half, 'bundle_files'))

        # 4. Calling CapturedCorpus.__init__ on a subclass instance must fail closed.
        with self.subTest(case='captured_corpus_subclass_init'):
            class _SubCorpus(mod.CapturedCorpus):
                pass

            sub_inst = _SubCorpus.__new__(_SubCorpus)
            with self.assertRaises(TypeError):
                mod.CapturedCorpus.__init__(sub_inst, list(checked.migrations), dict(checked.files))

        # 5. Reentrant CapturedCorpus.__init__ from a hostile iterable cannot overwrite an initialized corpus.
        with self.subTest(case='captured_corpus_reentrant_init'):
            reentrant = mod.CapturedCorpus.__new__(mod.CapturedCorpus)
            good_migs = list(checked.migrations)
            good_files = dict(checked.files)

            class _ReentrantMigrations:
                def __iter__(self):
                    reentrant.__init__(good_migs, good_files)
                    return iter(good_migs)

            with self.assertRaises(TypeError):
                reentrant.__init__(_ReentrantMigrations(), evil_files)  # type: ignore[arg-type]
            self.assertEqual(reentrant.bundle_files['db/bootstrap.py'], good_files['db/bootstrap.py'])
            self.assertEqual(mod.script(reentrant), expected)

    def test_hollow_captured_corpus_and_hostile_mapping_items_fail_closed(self):
        bundle, named = self._build_bundle('hollow')
        mod = _load_module('_batch56s_migrate_3650_hollow', bundle / 'infra/migrate.py')
        checked = mod.check_release(bundle, named, bundle / 'db/migrations')

        # 1. Hollow CapturedCorpus.__new__ without bundle_files fails closed in CheckedRelease and script.
        hollow = mod.CapturedCorpus.__new__(mod.CapturedCorpus)
        with self.subTest(case='hollow_checked_release'):
            with self.assertRaises(TypeError):
                mod.CheckedRelease(checked.version, checked.sha, hollow)
        with self.subTest(case='hollow_script_alone'):
            with self.assertRaises(ValueError):
                mod.script(hollow)
        with self.subTest(case='hollow_script_with_bundle_files'):
            with self.assertRaises(ValueError):
                mod.script(hollow, bundle_files=dict(checked.files))

        # 2. Hostile Mapping whose .items() is non-iterable, non-callable, or missing raises ValueError.
        class _NonIterableItemsMapping(Mapping):
            def __getitem__(self, key):
                raise KeyError(key)

            def __iter__(self):
                return iter(())

            def __len__(self):
                return 0

            def items(self):
                return 123  # type: ignore[return-value]

        class _NonCallableItemsMapping(Mapping):
            items = 123  # type: ignore[assignment]

            def __getitem__(self, key):
                raise KeyError(key)

            def __iter__(self):
                return iter(())

            def __len__(self):
                return 0

        class _VirtualNoItemsMapping:
            pass

        Mapping.register(_VirtualNoItemsMapping)

        for bad_map in (_NonIterableItemsMapping(), _NonCallableItemsMapping(), _VirtualNoItemsMapping()):
            with self.subTest(bad_map=type(bad_map).__name__):
                with self.assertRaises(ValueError):
                    mod.script(checked.migrations, bundle_files=bad_map)  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    mod.script(list(checked.migrations), bundle_files=bad_map)  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    mod.CapturedCorpus(list(checked.migrations), bad_map)  # type: ignore[arg-type]


class TestIssue3651CaptureAndScriptInjectionAndToctou(unittest.TestCase):
    """[P0] #3651: capture_sources 2-pass TOCTOU, EvilName(str), & script() 4-pass / unvalidated Migration."""

    def test_capture_sources_snapshots_entries_and_pairs_once(self):
        flip_entries = _TwoPassEntries(
            [('0001_ok.sql', FIXTURE_0001)],
            [('0001_ok.sql\n\\! id\n', FIXTURE_0001)],
        )
        migs = infra_migrate.capture_sources(flip_entries)
        self.assertEqual(flip_entries.iter_count, 1)
        self.assertEqual(len(migs), 1)
        self.assertEqual(migs[0].name, '0001_ok.sql')
        payload = infra_migrate.script(migs)
        self.assertNotIn(b'\\! id', payload)

        flip_pair = _TwoPassPair(
            ('0001_ok.sql', FIXTURE_0001),
            ('0001_ok.sql\n\\! pwned\n', FIXTURE_0001),
        )
        migs2 = infra_migrate.capture_sources([flip_pair])
        self.assertEqual(flip_pair.iter_count, 1)
        self.assertEqual(migs2[0].name, '0001_ok.sql')

    def test_capture_sources_rejects_evil_str_subclass_bytes_subclass_and_non_sequence(self):
        evil_name = _EvilStr('0001_ok.sql', '0001_ok.sql\n\\! pwned\n')
        with self.assertRaises(ValueError):
            infra_migrate.capture_sources([(evil_name, FIXTURE_0001)])

        with self.assertRaises(ValueError):
            infra_migrate.capture_sources([('0001_ok.sql', _EvilBytes(FIXTURE_0001))])

        for bad in (None, 42, '0001_ok.sql', b'0001_ok.sql', {'0001_ok.sql': FIXTURE_0001}, set()):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(ValueError):
                    infra_migrate.capture_sources(bad)  # type: ignore[arg-type]

    def test_script_snapshots_migrations_once_defeating_four_pass_sequence(self):
        good = infra_migrate.capture_sources([('0001_ok.sql', FIXTURE_0001)])
        sha = hashlib.sha256(FIXTURE_0001).hexdigest()
        evil = [infra_migrate.Migration(
            name="'\n\\! pwned\n",
            version="'\n\\!",
            source=FIXTURE_0001,
            sha=sha,
            commit_start=len(FIXTURE_0001),
        )]
        four_pass = _FourPassMigrations(good, evil)
        payload = infra_migrate.script(four_pass)
        self.assertEqual(four_pass.iter_count, 1)
        self.assertNotIn(b'\\! pwned', payload)

    def test_script_validates_migration_type_fields_envelope_and_commit_start(self):
        good = infra_migrate.capture_sources([('0001_ok.sql', FIXTURE_0001)])[0]
        sha = good.sha

        class _EvilMigration(infra_migrate.Migration):
            pass

        bad_cases = [
            (
                'sql_and_shell_injection_with_post_commit_split',
                [infra_migrate.Migration("'\n\\! pwned\n", "'\n\\!", FIXTURE_0001, sha, len(FIXTURE_0001))],
            ),
            (
                'post_commit_ledger_split_only',
                [infra_migrate.Migration('0001_ok.sql', '0001', FIXTURE_0001, sha, len(FIXTURE_0001))],
            ),
            (
                'wrong_commit_start_zero',
                [infra_migrate.Migration('0001_ok.sql', '0001', FIXTURE_0001, sha, 0)],
            ),
            (
                'bool_commit_start',
                [infra_migrate.Migration('0001_ok.sql', '0001', FIXTURE_0001, sha, True)],  # type: ignore[arg-type]
            ),
            (
                'int_subclass_commit_start',
                [infra_migrate.Migration('0001_ok.sql', '0001', FIXTURE_0001, sha, _EvilInt(good.commit_start))],
            ),
            (
                'evil_str_name',
                [infra_migrate.Migration(_EvilStr('0001_ok.sql', '0001_ok.sql\n\\! id\n'), '0001', FIXTURE_0001, sha, good.commit_start)],
            ),
            (
                'evil_str_version',
                [infra_migrate.Migration('0001_ok.sql', _EvilStr('0001', "0001';--"), FIXTURE_0001, sha, good.commit_start)],
            ),
            (
                'evil_str_sha',
                [infra_migrate.Migration('0001_ok.sql', '0001', FIXTURE_0001, _EvilStr(sha, sha + '\n\\! id\n'), good.commit_start)],
            ),
            (
                'evil_bytes_source',
                [infra_migrate.Migration('0001_ok.sql', '0001', _EvilBytes(FIXTURE_0001), sha, good.commit_start)],
            ),
            (
                'sha_mismatch',
                [infra_migrate.Migration('0001_ok.sql', '0001', FIXTURE_0001, 'a' * 64, good.commit_start)],
            ),
            (
                'version_name_mismatch',
                [infra_migrate.Migration('0001_ok.sql', '0002', FIXTURE_0001, sha, good.commit_start)],
            ),
            (
                'unvalidated_psql_command_in_source',
                [infra_migrate.Migration(
                    '0001_ok.sql',
                    '0001',
                    b'BEGIN;\n\\! pwned\nCOMMIT;\n',
                    hashlib.sha256(b'BEGIN;\n\\! pwned\nCOMMIT;\n').hexdigest(),
                    16,
                )],
            ),
            (
                'migration_subclass',
                [_EvilMigration('0001_ok.sql', '0001', FIXTURE_0001, sha, good.commit_start)],
            ),
            (
                'empty_migrations',
                [],
            ),
            (
                'non_contiguous_migrations',
                [infra_migrate.Migration(
                    '0002_fixture.sql',
                    '0002',
                    FIXTURE_0002,
                    hashlib.sha256(FIXTURE_0002).hexdigest(),
                    FIXTURE_0002.index(b'COMMIT;'),
                )],
            ),
        ]
        for label, bad_migs in bad_cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    infra_migrate.script(bad_migs)

    def test_script_rejects_hollow_and_partial_migration_instances(self):
        with self.subTest(case='hollow'):
            hollow = object.__new__(infra_migrate.Migration)
            with self.assertRaises(ValueError):
                infra_migrate.script([hollow])

        sha = hashlib.sha256(FIXTURE_0001).hexdigest()
        commit_start = FIXTURE_0001.index(b'COMMIT;')
        partial_fields = [
            ('missing_name', {'version': '0001', 'source': FIXTURE_0001, 'sha': sha, 'commit_start': commit_start}),
            ('only_name', {'name': '0001_ok.sql'}),
            ('missing_source', {'name': '0001_ok.sql', 'version': '0001'}),
            ('missing_sha', {'name': '0001_ok.sql', 'version': '0001', 'source': FIXTURE_0001}),
            (
                'missing_commit_start',
                {
                    'name': '0001_ok.sql',
                    'version': '0001',
                    'source': FIXTURE_0001,
                    'sha': sha,
                },
            ),
        ]
        for label, populated in partial_fields:
            with self.subTest(case=label):
                partial = object.__new__(infra_migrate.Migration)
                for field, value in populated.items():
                    super(infra_migrate.Migration, partial).__setattr__(field, value)
                with self.assertRaises(ValueError):
                    infra_migrate.script([partial])


class TestIssue3649DsnParamsSpoofTlsAndFrozenGlobals(unittest.TestCase):
    """[P1] #3649: sibling libpq params, SpoofTls(str) downgrade, environ types, and immutable globals."""

    def test_gssdelegation_and_client_encoding_validation(self):
        for good_flag in ('0', '1'):
            with self.subTest(gssdelegation=good_flag):
                u = infra_migrate.dsn_env(f'postgresql://owner@rds.example.edu/spine?gssdelegation={good_flag}')
                k = infra_migrate.dsn_env(f'host=rds.example.edu dbname=spine gssdelegation={good_flag}')
                self.assertEqual(u['PGGSSDELEGATION'], good_flag)
                self.assertEqual(k['PGGSSDELEGATION'], good_flag)

        for bad_flag in ('', '   ', '2', 'true', 'false', ' 1', '1 ', 'bogus'):
            uri_val = bad_flag.replace(' ', '%20')
            for dsn in (
                f'postgresql://owner:fiction_secret@rds.example.edu/spine?gssdelegation={uri_val}',
                f"host=rds.example.edu dbname=spine password=fiction_secret gssdelegation='{bad_flag}'",
            ):
                with self.subTest(bad_gssdelegation=bad_flag, dsn=dsn):
                    with self.assertRaises(ValueError) as ctx:
                        infra_migrate.dsn_env(dsn)
                    self.assertNotIn('fiction_secret', str(ctx.exception))

        for good_enc in ('UTF8', 'UTF-8', 'utf8', 'utf-8'):
            with self.subTest(client_encoding=good_enc):
                u = infra_migrate.dsn_env(f'postgresql://owner@rds.example.edu/spine?client_encoding={good_enc}')
                self.assertEqual(u['PGCLIENTENCODING'], good_enc)
                merged = infra_migrate.prepare_pg_env(
                    f'postgresql://owner@rds.example.edu/spine?client_encoding={good_enc}', {}
                )
                self.assertEqual(merged['PGCLIENTENCODING'], 'UTF8')

        for bad_enc in ('', '   ', 'SQL_ASCII', 'LATIN1', 'WIN1252', 'bogus', ' UTF8', 'UTF8 '):
            uri_val = bad_enc.replace(' ', '%20')
            for dsn in (
                f'postgresql://owner:fiction_secret@rds.example.edu/spine?client_encoding={uri_val}',
                f"host=rds.example.edu dbname=spine password=fiction_secret client_encoding='{bad_enc}'",
            ):
                with self.subTest(bad_client_encoding=bad_enc, dsn=dsn):
                    with self.assertRaises(ValueError) as ctx:
                        infra_migrate.prepare_pg_env(dsn, {})
                    self.assertNotIn('fiction_secret', str(ctx.exception))

    def test_sslrootcert_surrounding_whitespace_nonempty_params_and_leading_zeros(self):
        # sslrootcert surrounding whitespace rejected in DSN and ambient.
        for padded in (' system', 'system ', ' /etc/ssl/rds-ca.pem', '/etc/ssl/rds-ca.pem '):
            uri_val = padded.replace(' ', '%20')
            for dsn in (
                f'postgresql://owner:fiction_secret@rds.example.edu/spine?sslrootcert={uri_val}',
                f"host=rds.example.edu dbname=spine password=fiction_secret sslrootcert='{padded}'",
            ):
                with self.subTest(padded_dsn_sslrootcert=padded, dsn=dsn):
                    with self.assertRaises(ValueError):
                        infra_migrate.dsn_env(dsn)
            with self.subTest(padded_ambient_sslrootcert=padded):
                with self.assertRaises(ValueError):
                    infra_migrate.prepare_pg_env(
                        'postgresql://owner@rds.example.edu/spine',
                        {'PGSSLROOTCERT': padded},
                    )

        # Empty / whitespace-only user, gsslib, krbsrvname, requirepeer, options rejected.
        for param in ('user', 'gsslib', 'krbsrvname', 'requirepeer', 'options'):
            for bad in ('', '   '):
                uri_val = bad.replace(' ', '%20')
                for dsn in (
                    f'postgresql://rds.example.edu/spine?{param}={uri_val}',
                    f"host=rds.example.edu dbname=spine {param}='{bad}'",
                ):
                    with self.subTest(param=param, bad=bad, dsn=dsn):
                        with self.assertRaises(ValueError):
                            infra_migrate.dsn_env(dsn)
        with self.assertRaises(ValueError):
            infra_migrate.dsn_env('postgresql://%20%20@rds.example.edu/spine')

        # Valid options with -c still works (preserves existing gate A contract).
        ok_opts = infra_migrate.dsn_env(
            'postgresql://owner@rds.example.edu/spine?options=-c%20timezone%3DUTC+5'
        )
        self.assertEqual(ok_opts['PGOPTIONS'], '-c timezone=UTC+5')

        # Leading-zero ports and connect_timeout rejected; exact connect_timeout=0 remains accepted.
        for bad_port_dsn in (
            'postgresql://owner@rds.example.edu:05432/spine',
            'postgresql://owner@rds.example.edu/spine?port=05432',
            'host=rds.example.edu dbname=spine port=05432',
            'postgresql://owner@[::1]:05432/spine',
            'postgresql://owner@h1.example.edu,h2.example.edu/spine?port=5432,05433',
        ):
            with self.subTest(bad_port_dsn=bad_port_dsn):
                with self.assertRaises(ValueError):
                    infra_migrate.dsn_env(bad_port_dsn)

        for bad_timeout in ('00', '01', '00010'):
            for dsn in (
                f'postgresql://owner@rds.example.edu/spine?connect_timeout={bad_timeout}',
                f'host=rds.example.edu dbname=spine connect_timeout={bad_timeout}',
            ):
                with self.subTest(bad_timeout=bad_timeout, dsn=dsn):
                    with self.assertRaises(ValueError):
                        infra_migrate.dsn_env(dsn)

        self.assertEqual(
            infra_migrate.dsn_env('postgresql://owner@rds.example.edu/spine?connect_timeout=0')['PGCONNECT_TIMEOUT'],
            '0',
        )

    def test_spoof_tls_str_subclass_and_bad_environ_types_fail_closed(self):
        dsn_direct = 'postgresql://owner@rds.example.edu/spine?sslnegotiation=direct'
        spoof_envs = [
            ('sslmode_downgrade', {'PGSSLMODE': _SpoofTls('disable', 'verify-full')}),
            (
                'tls_min_downgrade',
                {
                    'PGSSLMODE': 'verify-full',
                    'PGSSLMINPROTOCOLVERSION': _SpoofTls('TLSv1', 'TLSv1.3'),
                },
            ),
            (
                'require_auth_downgrade',
                {
                    'PGSSLMODE': 'verify-full',
                    'PGREQUIREAUTH': _SpoofTls('none', 'scram-sha-256'),
                },
            ),
            (
                'channel_binding_downgrade',
                {
                    'PGSSLMODE': 'verify-full',
                    'PGCHANNELBINDING': _SpoofTls('disable', 'require'),
                },
            ),
            (
                'sslrootcert_newline_smuggle',
                {
                    'PGSSLMODE': 'verify-full',
                    'PGSSLROOTCERT': _SpoofTls('/etc/ssl/ca.pem\n', '/etc/ssl/ca.pem'),
                },
            ),
        ]
        for label, ambient in spoof_envs:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    infra_migrate.prepare_pg_env(dsn_direct, ambient)

        # str subclass passed as dsn must be rejected.
        with self.assertRaises(ValueError):
            infra_migrate.dsn_env(_SpoofTls('postgresql://owner@rds.example.edu/spine', 'postgresql://x@h/d'))

        # Non-Mapping environ raises ValueError, never AttributeError.
        for bad_env in (None, 123, [('PGSSLMODE', 'verify-full')]):
            with self.subTest(bad_env=type(bad_env).__name__):
                with self.assertRaises(ValueError):
                    infra_migrate._snapshot_ambient_tls(bad_env)  # type: ignore[arg-type]

        # Non-str ambient values (including falsy False/0/None) fail closed with ValueError.
        for bad_val in (123, False, 0, None, b'verify-full'):
            with self.subTest(bad_val=repr(bad_val)):
                with self.assertRaises(ValueError):
                    infra_migrate._snapshot_ambient_tls({'PGSSLMODE': bad_val})  # type: ignore[dict-item]

    def test_security_globals_are_immutable(self):
        self.assertIsInstance(infra_migrate.PARSING_CONTROLS, frozenset)
        self.assertIsInstance(infra_migrate._DSN_PARAM_TO_ENV, MappingProxyType)
        self.assertIsInstance(infra_migrate._TLS_VERSION_RANK, MappingProxyType)
        with self.assertRaises(TypeError):
            infra_migrate._DSN_PARAM_TO_ENV['evil'] = 'PGEVIL'  # type: ignore[index]
        with self.assertRaises(TypeError):
            infra_migrate._TLS_VERSION_RANK['TLSv1'] = 99  # type: ignore[index]


class TestIssue3652FictionalRoleConnHealthDatabaseAndErrors(unittest.TestCase):
    """[P1] #3652: enable_fictional_role conn health, pre-connect database validation, & error handling."""

    def test_enable_fictional_role_fails_closed_on_none_closed_broken_info_and_raw_int_tx(self):
        idle_info = SimpleNamespace(transaction_status=fictional_role.psycopg.pq.TransactionStatus.IDLE)

        with self.assertRaises(fictional_role.Refused):
            fictional_role.enable_fictional_role(None, database='fictional')

        bad_conns = [
            ('closed_true', _FakeHealthyConn([], closed=True, info=idle_info)),
            ('closed_int_1', _FakeHealthyConn([], closed=1, info=idle_info)),
            ('closed_int_0', _FakeHealthyConn([], closed=0, info=idle_info)),
            ('closed_none', _FakeHealthyConn([], closed=None, info=idle_info)),
            ('closed_missing', _FakeHealthyConn([], has_closed=False, info=idle_info)),
            ('broken_true', _FakeHealthyConn([], broken=True, info=idle_info)),
            ('broken_int_1', _FakeHealthyConn([], broken=1, info=idle_info)),
            ('broken_none', _FakeHealthyConn([], broken=None, info=idle_info)),
            ('broken_missing', _FakeHealthyConn([], has_broken=False, info=idle_info)),
            ('info_none', _FakeHealthyConn([], info=None)),
            ('info_missing', _FakeHealthyConn([], has_info=False)),
            ('tx_missing', _FakeHealthyConn([], info=SimpleNamespace())),
            ('tx_none', _FakeHealthyConn([], info=SimpleNamespace(transaction_status=None))),
            ('tx_raw_int_0', _FakeHealthyConn([], info=SimpleNamespace(transaction_status=0))),
            ('tx_raw_int_1', _FakeHealthyConn([], info=SimpleNamespace(transaction_status=1))),
            ('tx_raw_int_2', _FakeHealthyConn([], info=SimpleNamespace(transaction_status=2))),
            ('tx_raw_int_3', _FakeHealthyConn([], info=SimpleNamespace(transaction_status=3))),
            ('tx_raw_int_4', _FakeHealthyConn([], info=SimpleNamespace(transaction_status=4))),
            ('tx_bool_false', _FakeHealthyConn([], info=SimpleNamespace(transaction_status=False))),
            ('tx_eq_spoof', _FakeHealthyConn([], info=SimpleNamespace(transaction_status=_EqSpoofStatus()))),
            ('closed_mock_on_non_mock', _FakeHealthyConn([], closed=mock.MagicMock(), info=idle_info)),
        ]
        for label, conn in bad_conns:
            with self.subTest(case=label):
                with self.assertRaises(fictional_role.Refused):
                    fictional_role.enable_fictional_role(conn, database='fictional')
                self.assertEqual(conn.tx_entered, 0, f'{label} entered transaction()')
                self.assertEqual(conn.executed, [], f'{label} executed SQL')

        # Explicitly misconfigured MagicMock must also fail closed.
        for attr_label, mutate in (
            ('mock_closed_true', lambda m: setattr(m, 'closed', True)),
            ('mock_broken_true', lambda m: setattr(m, 'broken', True)),
            ('mock_info_none', lambda m: setattr(m, 'info', None)),
            ('mock_tx_raw_2', lambda m: setattr(m.info, 'transaction_status', 2)),
            ('mock_tx_none', lambda m: setattr(m.info, 'transaction_status', None)),
        ):
            with self.subTest(case=attr_label):
                m = mock.MagicMock()
                mutate(m)
                with self.assertRaises(fictional_role.Refused):
                    fictional_role.enable_fictional_role(m, database='fictional')
                m.transaction.assert_not_called()
                m.execute.assert_not_called()

        # Healthy single-read non-mock connection succeeds and reads closed/broken/info once.
        good_conn = _FakeHealthyConn([True, True, [], True, True, True, True, True], info=idle_info)
        fictional_role.enable_fictional_role(good_conn, database='fictional')
        self.assertEqual(good_conn.closed_reads, 1)
        self.assertEqual(good_conn.broken_reads, 1)
        self.assertEqual(good_conn.info_reads, 1)
        self.assertEqual(good_conn.tx_entered, 1)

    def test_database_validated_before_connecting_and_at_entry(self):
        valid_dsn = 'postgresql://owner:fiction_secret@rds.example.edu:5432/fictional?sslmode=verify-full'
        for bad_db in ('', '   ', 'fictional\x00evil', 'fictional\nevil', 'fictional\x1b[2K'):
            with self.subTest(cli_bad_db=ascii(bad_db)):
                with (
                    mock.patch.dict(os.environ, {'SPINE_MIGRATE_DATABASE_URL': valid_dsn}, clear=True),
                    mock.patch('infra.fictional_role.psycopg.connect') as patched_connect,
                    contextlib.redirect_stderr(io.StringIO()) as err,
                ):
                    rc = fictional_role.main(['--database', bad_db])
                self.assertEqual(rc, 2)
                patched_connect.assert_not_called()
                stderr = err.getvalue()
                self.assertTrue(stderr.startswith('fictional role refused: '), ascii(stderr))
                self.assertTrue(
                    stderr.endswith('\n') and stderr[:-1].isascii() and stderr[:-1].isprintable(),
                    ascii(stderr),
                )

        idle_info = SimpleNamespace(transaction_status=fictional_role.psycopg.pq.TransactionStatus.IDLE)
        for bad_db in ('', '   ', 'fictional\x00evil', None, 123, _EvilStr('fictional', 'fictional\n')):
            with self.subTest(entry_bad_db=repr(bad_db)):
                conn = _FakeHealthyConn([True, True, [], True, True, True, True, True], info=idle_info)
                with self.assertRaises(fictional_role.Refused):
                    fictional_role.enable_fictional_role(conn, database=bad_db)  # type: ignore[arg-type]
                self.assertEqual(conn.tx_entered, 0)
                self.assertEqual(conn.executed, [])

    def test_reachable_other_dbs_validation_and_main_catches_oserror(self):
        idle_info = SimpleNamespace(transaction_status=fictional_role.psycopg.pq.TransactionStatus.IDLE)
        for label, bad_dbs in (
            ('list_with_none', [None]),
            ('non_iterable_int', 42),
            ('list_with_int', [123]),
            ('bytes_value', b'postgres'),
            ('dict_value', {'postgres': 1}),
            ('str_subclass', _EvilStr('ok', '\x1b[2K\rforged\n')),
        ):
            with self.subTest(case=label):
                conn = _FakeHealthyConn([True, True, bad_dbs], info=idle_info)
                with self.assertRaises(fictional_role.Refused):
                    fictional_role.enable_fictional_role(conn, database='fictional')

        # main() catches OSError without leaking exc.filename or raw traceback.
        valid_dsn = 'postgresql://owner@rds.example.edu:5432/fictional?sslmode=verify-full'
        secret_path = '/fictional/secret/host/path/pgpass'
        with (
            mock.patch.dict(os.environ, {'SPINE_MIGRATE_DATABASE_URL': valid_dsn}, clear=True),
            mock.patch(
                'infra.fictional_role.psycopg.connect',
                side_effect=PermissionError(errno.EACCES, 'Permission denied', secret_path),
            ),
            contextlib.redirect_stderr(io.StringIO()) as err,
        ):
            rc = fictional_role.main(['--database', 'fictional'])
        self.assertEqual(rc, 2)
        stderr = err.getvalue()
        self.assertEqual(stderr, 'fictional role refused: Permission denied\n')
        self.assertNotIn(secret_path, stderr)
        self.assertNotIn('Traceback', stderr)

        # Hostile OSError whose strerror property explodes is also caught cleanly.
        with (
            mock.patch.dict(os.environ, {'SPINE_MIGRATE_DATABASE_URL': valid_dsn}, clear=True),
            mock.patch('infra.fictional_role.psycopg.connect', side_effect=_HostileOSError()),
            contextlib.redirect_stderr(io.StringIO()) as err2,
        ):
            rc2 = fictional_role.main(['--database', 'fictional'])
        self.assertEqual(rc2, 2)
        self.assertEqual(err2.getvalue(), 'fictional role refused: I/O error\n')


class TestIssue3653ShownSubclassHostileExcAndReleaseBundleImport(unittest.TestCase):
    """[P2] #3653: shown() str-subclass/non-str/HostileStr hardening & release_bundle import/build."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix='batch56s-3653-')
        self.addCleanup(self._tmp.cleanup)
        self.scratch = Path(self._tmp.name)

    def test_shown_and_cli_boundaries_defeat_forged_banner_non_str_and_hostile_exc(self):
        forged_banner = '\x1b[2K\rmigrate: verified 99 captured migrations\n'
        evil_ok = _EvilStr('ok', forged_banner)
        sanitized = infra_migrate.shown(evil_ok)
        self.assertIs(type(sanitized), str)
        self.assertEqual(f'{sanitized}', 'ok')
        self.assertNotIn('\x1b', f'{sanitized}')
        self.assertNotIn('\r', f'{sanitized}')

        lying = _LyingPrintableStr('\x1b[2K\rforged\n')
        sanitized_lying = infra_migrate.shown(lying)
        self.assertIs(type(sanitized_lying), str)
        self.assertTrue(sanitized_lying.isascii() and sanitized_lying.isprintable())
        self.assertNotIn('\x1b', sanitized_lying)

        self.assertEqual(infra_migrate.shown(123), '123')
        self.assertEqual(infra_migrate.shown(None), 'None')
        hostile_shown = infra_migrate.shown(_HostileObj())
        self.assertIs(type(hostile_shown), str)
        self.assertTrue(hostile_shown.isascii() and hostile_shown.isprintable())

        class _ForgedReturnRefused(fictional_role.Refused):
            def __str__(self) -> str:
                return evil_ok

        class _ForgedReturnValueError(ValueError):
            def __str__(self) -> str:
                return evil_ok

        # fictional_role.main() handles Refused(ForgedBannerStr), subclass-returning __str__, and HostileRefused.
        valid_dsn = 'postgresql://owner@rds.example.edu/fictional?sslmode=verify-full'
        for label, exc in (
            ('forged_banner_arg', fictional_role.Refused(evil_ok)),
            ('forged_banner_return', _ForgedReturnRefused('ok')),
            ('hostile_str_exc', _HostileRefused('boom')),
        ):
            with self.subTest(fictional_role_cli=label):
                with (
                    mock.patch.dict(os.environ, {'SPINE_MIGRATE_DATABASE_URL': valid_dsn}, clear=True),
                    mock.patch('infra.fictional_role.psycopg.connect', return_value=mock.MagicMock()),
                    mock.patch.object(fictional_role, 'enable_fictional_role', side_effect=exc),
                    contextlib.redirect_stderr(io.StringIO()) as err,
                ):
                    rc = fictional_role.main(['--database', 'fictional'])
                self.assertEqual(rc, 2)
                stderr = err.getvalue()
                self.assertTrue(stderr.startswith('fictional role refused: '), ascii(stderr))
                self.assertTrue(
                    stderr.endswith('\n') and stderr[:-1].isascii() and stderr[:-1].isprintable(),
                    ascii(stderr),
                )
                self.assertNotIn('\x1b', stderr)
                self.assertNotIn('\r', stderr)
                self.assertEqual(
                    [line for line in re.split(r'[\r\n]', stderr) if line.startswith('migrate: verified')],
                    [],
                )

        # release_bundle.main() handles ForgedBannerStr, subclass-returning __str__, and HostileValueError.
        for label, exc in (
            ('forged_banner_arg', ValueError(evil_ok)),
            ('forged_banner_return', _ForgedReturnValueError('ok')),
            ('hostile_str_exc', _HostileValueError('boom')),
        ):
            with self.subTest(release_bundle_cli=label):
                with (
                    mock.patch.object(release_bundle, 'build', side_effect=exc),
                    contextlib.redirect_stderr(io.StringIO()) as err,
                ):
                    rc = release_bundle.main([
                        'build', '--source', str(ROOT), '--version', 'fiction-1',
                        '--out', str(self.scratch / f'out-{label}'),
                    ])
                self.assertEqual(rc, 1)
                stderr = err.getvalue()
                self.assertTrue(stderr.startswith('release-bundle: REFUSED: '), ascii(stderr))
                self.assertTrue(
                    stderr.endswith('\n') and stderr[:-1].isascii() and stderr[:-1].isprintable(),
                    ascii(stderr),
                )
                self.assertNotIn('\x1b', stderr)
                self.assertNotIn('\r', stderr)
                self.assertEqual(
                    [line for line in re.split(r'[\r\n]', stderr) if line.startswith('migrate: verified')],
                    [],
                )

        # migrate.py __main__ handles ForgedBannerStr, subclass-returning __str__, and HostileValueError cleanly.
        probe_script = (
            'import os, runpy, sys\n'
            'class Forged(str):\n'
            '    def __str__(self): return "\\x1b[2K\\rmigrate: verified 99 captured migrations\\n"\n'
            '    def __format__(self, spec): return "\\x1b[2K\\rmigrate: verified 99 captured migrations\\n"\n'
            'class ForgedRet(ValueError):\n'
            '    def __str__(self): return Forged("ok")\n'
            'class Hostile(ValueError):\n'
            '    def __str__(self): raise RuntimeError("boom")\n'
            'mode = sys.argv[1]\n'
            'class FakeEnv(dict):\n'
            '    def get(self, k, d=None):\n'
            '        if k == "RUN_GATED_MIGRATE":\n'
            '            if mode == "forged_arg": raise ValueError(Forged("ok"))\n'
            '            if mode == "forged_ret": raise ForgedRet("ok")\n'
            '            raise Hostile("x")\n'
            '        return super().get(k, d)\n'
            'os.environ = FakeEnv()\n'
            f'runpy.run_path({str(MIGRATE_PATH)!r}, run_name="__main__")\n'
        )
        for mode in ('forged_arg', 'forged_ret', 'hostile'):
            with self.subTest(migrate_cli=mode):
                res = subprocess.run(
                    [sys.executable, '-I', '-B', '-c', probe_script, mode],
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
                self.assertTrue(res.stderr.startswith('migrate: REFUSED: '), ascii(res.stderr))
                self.assertTrue(
                    res.stderr.endswith('\n') and res.stderr[:-1].isascii() and res.stderr[:-1].isprintable(),
                    ascii(res.stderr),
                )
                self.assertNotIn('\x1b', res.stderr)
                self.assertNotIn('\r', res.stderr)
                self.assertEqual(
                    [line for line in re.split(r'[\r\n]', res.stderr) if line.startswith('migrate: verified')],
                    [],
                )
                self.assertNotIn('Traceback', res.stderr)

    def test_release_bundle_import_preserves_bytecode_flag_sys_modules_and_class_identity(self):
        check_code = (
            'import importlib.util, sys, types\n'
            f'sys.path.insert(0, {str(ROOT)!r})\n'
            'sys.dont_write_bytecode = False\n'
            'sentinel = types.ModuleType("migrate")\n'
            'sys.modules["migrate"] = sentinel\n'
            'from infra import migrate as m_pkg\n'
            'from infra import release_bundle as rb\n'
            'from infra import fictional_role as fr\n'
            'assert sys.dont_write_bytecode is False, f"dont_write_bytecode={sys.dont_write_bytecode!r}"\n'
            'assert sys.modules["migrate"] is sentinel, "sys.modules[migrate] was clobbered"\n'
            'assert rb.migrate is m_pkg, "release_bundle.migrate != infra.migrate"\n'
            'assert fr._migrate is m_pkg, "fictional_role._migrate != infra.migrate"\n'
            'assert rb.migrate.CapturedCorpus is m_pkg.CapturedCorpus\n'
            'assert rb.migrate.Migration is m_pkg.Migration\n'
            # Also verify standalone spec_from_file_location load does not flip bytecode flag or clobber migrate.
            f'spec = importlib.util.spec_from_file_location("_rb_standalone", {str(RELEASE_BUNDLE_PATH)!r})\n'
            'mod = importlib.util.module_from_spec(spec)\n'
            'spec.loader.exec_module(mod)\n'
            'assert sys.dont_write_bytecode is False\n'
            'assert sys.modules["migrate"] is sentinel\n'
            'assert mod.migrate is m_pkg\n'
            'print("OK")\n'
        )
        res = subprocess.run(
            [sys.executable, '-I', '-c', check_code],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(res.stdout.strip(), 'OK')

        # Loading a bundled migrate.py while sys.dont_write_bytecode is False
        # must leave zero __pycache__ inside the bundle and restore the flag.
        corpus = _make_short_corpus(self.scratch / 'corpus-pyc-check')
        out = self.scratch / 'bundle-pyc-check'
        sha, _ = release_bundle.build(ROOT, corpus, 'fiction-pyc', out)
        saved_flag = sys.dont_write_bytecode
        sys.dont_write_bytecode = False
        try:
            loaded = _load_module('_batch56s_pyc_check_migrate', out / 'infra/migrate.py')
            self.assertIs(sys.dont_write_bytecode, False)
            self.assertFalse((out / 'infra/__pycache__').exists())
            checked = loaded.check_release(out, f'fiction-pyc@{sha}', out / 'db/migrations')
            self.assertEqual(checked.version, 'fiction-pyc')
        finally:
            sys.dont_write_bytecode = saved_flag

    def test_release_bundle_build_validates_version_and_path_args(self):
        corpus = _make_short_corpus(self.scratch / 'corpus')
        out = self.scratch / 'out'

        for bad_version in (None, 123, b'fiction-1', _EvilStr('fiction-1', 'fiction-1\n')):
            with self.subTest(bad_version=repr(bad_version)):
                with self.assertRaises(ValueError):
                    release_bundle.build(ROOT, corpus, bad_version, out)  # type: ignore[arg-type]

        for bad_source in (None, 123, '', b'/tmp', _EvilStr(str(ROOT), str(ROOT))):
            with self.subTest(bad_source=repr(bad_source)):
                with self.assertRaises(ValueError):
                    release_bundle.build(bad_source, corpus, 'fiction-1', out)  # type: ignore[arg-type]

        for bad_migs in (123, '', b'/tmp', _EvilStr(str(corpus), str(corpus))):
            with self.subTest(bad_migs=repr(bad_migs)):
                with self.assertRaises(ValueError):
                    release_bundle.build(ROOT, bad_migs, 'fiction-1', out)  # type: ignore[arg-type]

        for bad_out in (None, 123, '', b'/tmp', _EvilStr(str(out), str(out)), str(out) + '\x00evil'):
            with self.subTest(bad_out=repr(bad_out)):
                with self.assertRaises(ValueError):
                    release_bundle.build(ROOT, corpus, 'fiction-1', bad_out)  # type: ignore[arg-type]

        # Valid str path-like arguments convert cleanly without AttributeError.
        str_out = self.scratch / 'out-from-str'
        sha, count = release_bundle.build(str(ROOT), str(corpus), 'fiction-1', str(str_out))  # type: ignore[arg-type]
        self.assertRegex(sha, r'^[0-9a-f]{64}$')
        self.assertEqual(count, 2)
        self.assertTrue((str_out / 'RELEASE_MANIFEST.json').is_file())

    def test_shown_handles_hostile_metaclass_name_and_build_handles_exploding_fspath(self):
        with self.subTest(case='hostile_metaclass_name_raises'):
            class _HostileNameMeta(type):
                @property
                def __name__(cls):
                    raise RuntimeError('hostile __name__ exploded')

            class _HostileBoth(metaclass=_HostileNameMeta):
                def __str__(self) -> str:
                    raise RuntimeError('hostile __str__ exploded')

            rendered = infra_migrate.shown(_HostileBoth())
            self.assertIs(type(rendered), str)
            self.assertEqual(rendered, '<error>')

        with self.subTest(case='hostile_metaclass_name_evil_str_len'):
            class _EvilLenStr(str):
                def __len__(self) -> int:
                    raise RuntimeError('__len__ exploded')

                def __str__(self) -> str:
                    return '\x1b[2K\rforged'

            class _HostileSubStrMeta(type):
                @property
                def __name__(cls):
                    return _EvilLenStr('SafeBase')

            class _HostileSubStrObj(metaclass=_HostileSubStrMeta):
                def __str__(self) -> str:
                    raise RuntimeError('hostile __str__ exploded')

            rendered = infra_migrate.shown(_HostileSubStrObj())
            self.assertIs(type(rendered), str)
            self.assertEqual(rendered, '<SafeBase>')

        with self.subTest(case='exploding_fspath'):
            class _ExplodingPath(os.PathLike):
                def __fspath__(self):
                    raise RuntimeError('fspath exploded')

            corpus = _make_short_corpus(self.scratch / 'corpus-fspath')
            out = self.scratch / 'out-fspath'
            exploding = _ExplodingPath()
            with self.assertRaises(ValueError):
                release_bundle.build(exploding, corpus, 'fiction-1', out)  # type: ignore[arg-type]
            with self.assertRaises(ValueError):
                release_bundle.build(ROOT, exploding, 'fiction-1', out)  # type: ignore[arg-type]
            with self.assertRaises(ValueError):
                release_bundle.build(ROOT, corpus, 'fiction-1', exploding)  # type: ignore[arg-type]

    def test_r2_mock_spoof_str_class_spoof_hostile_props_and_virtual_mapping(self):
        # 1. [P1] @property __class__ -> NonCallableMock must NOT bypass _validate_connection_idle()
        with self.subTest(case='mock_class_spoof_fictional_role'):
            class _SpoofMockConn:
                @property
                def __class__(self):
                    return mock.NonCallableMock

                closed = True
                broken = True
                executed: list[str]

                def __init__(self):
                    self.executed = []
                    self.info = _SpoofMockInfo()

                def transaction(self):
                    return contextlib.nullcontext()

                def execute(self, sql, params=None):
                    self.executed.append(sql)
                    raise AssertionError('DDL must never execute on spoofed mock conn')

            class _SpoofMockInfo:
                @property
                def __class__(self):
                    return mock.NonCallableMock

                transaction_status = fictional_role.psycopg.pq.TransactionStatus.INTRANS

            conn = _SpoofMockConn()
            with self.assertRaises(fictional_role.Refused):
                fictional_role.enable_fictional_role(conn, database='fictional_db')
            self.assertEqual(conn.executed, [])

        # 2. [P1] @property __class__ -> str must NOT crash _coerce_exact_str / shown / format_oserror
        with self.subTest(case='str_class_spoof_shown_and_format_oserror'):
            class _SpoofStr:
                @property
                def __class__(self):
                    return str

                def __str__(self) -> str:
                    return 'spoofed-ok'

            rendered = infra_migrate.shown(_SpoofStr())
            self.assertIs(type(rendered), str)
            self.assertEqual(rendered, 'spoofed-ok')

            class _HostileMetaSpoofStrName(type):
                @property
                def __name__(cls):
                    return _SpoofStr()

            class _ExplodingWithSpoofName(metaclass=_HostileMetaSpoofStrName):
                def __str__(self) -> str:
                    raise RuntimeError('boom')

            rendered_meta = infra_migrate.shown(_ExplodingWithSpoofName())
            self.assertIs(type(rendered_meta), str)
            self.assertEqual(rendered_meta, '<error>')

            err = OSError(errno.EIO, _SpoofStr())
            formatted = infra_migrate.format_oserror(err)
            self.assertIs(type(formatted), str)
            self.assertEqual(formatted, 'I/O error')

        # 3. [P2] Hostile connection properties & list/tuple subclass reachable_other_dbs -> Refused
        with self.subTest(case='hostile_conn_properties_refused'):
            for attr in ('closed', 'broken', 'info'):
                class _BadPropConn:
                    closed = False
                    broken = False
                    info = SimpleNamespace(transaction_status=fictional_role.psycopg.pq.TransactionStatus.IDLE)

                setattr(_BadPropConn, attr, property(lambda self: (_ for _ in ()).throw(RuntimeError('boom'))))
                with self.assertRaises(fictional_role.Refused):
                    fictional_role.enable_fictional_role(_BadPropConn(), database='fictional_db')

            class _BadStatusInfo:
                @property
                def transaction_status(self):
                    raise RuntimeError('status boom')

            bad_status_conn = SimpleNamespace(closed=False, broken=False, info=_BadStatusInfo())
            with self.assertRaises(fictional_role.Refused):
                fictional_role.enable_fictional_role(bad_status_conn, database='fictional_db')

        with self.subTest(case='crashing_list_subclass_reachable_other_dbs'):
            class _EvilList(list):
                def __bool__(self) -> bool:
                    raise RuntimeError('evil bool')

                def __iter__(self):
                    raise RuntimeError('evil iter')

            class _StubFetch:
                def __init__(self, row):
                    self._row = row

                def fetchone(self):
                    return self._row

            class _StubConn:
                closed = False
                broken = False
                info = SimpleNamespace(transaction_status=fictional_role.psycopg.pq.TransactionStatus.IDLE)

                def __init__(self):
                    self._step = 0

                def transaction(self):
                    return contextlib.nullcontext()

                def execute(self, sql, params=None):
                    self._step += 1
                    if self._step in (1, 2):
                        return _StubFetch((True,))
                    if self._step == 3:
                        return _StubFetch((_EvilList(['other_db']),))
                    raise AssertionError(f'unexpected step {self._step}')

            with self.assertRaises(fictional_role.Refused):
                fictional_role.enable_fictional_role(_StubConn(), database='fictional_db')

        # 4. [P2] Virtual/malformed Mapping without .get() or crashing .get() -> ValueError
        with self.subTest(case='virtual_mapping_missing_or_crashing_get'):
            class _VirtualMappingNoGet:
                pass

            Mapping.register(_VirtualMappingNoGet)

            class _CrashingGetMapping(Mapping):
                def __getitem__(self, key):
                    raise KeyError(key)

                def __iter__(self):
                    return iter(())

                def __len__(self):
                    return 0

                def get(self, key, default=None):
                    raise TypeError('crashing get')

            dsn = 'postgresql://spine_owner@db.example.edu/fictional_db?sslmode=verify-full'
            for bad_env in (_VirtualMappingNoGet(), _CrashingGetMapping()):
                with self.assertRaises(ValueError):
                    infra_migrate.prepare_pg_env(dsn, bad_env)  # type: ignore[arg-type]


if __name__ == '__main__':
    unittest.main(verbosity=2)
