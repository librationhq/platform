"""Regression tests for #3527: str-subclass SQL injection and Source TOCTOU in db/bootstrap.py.

Fail-first witnesses covering:
1. Superuser SQL injection in ledger_guard(expected) via str-subclass __radd__.
2. Post-COMMIT superuser SQL injection via ledger_mode (@@MODE@@) in capture() / from_sources().
3. 4-pass Source.source TOCTOU, unvalidated Source subclasses/fields, and multi-pass containers
   defeating the _EXPECTED_45 cryptographic pin in from_sources() and corpus_digest().
"""
import hashlib
from pathlib import Path
import unittest

from db import bootstrap

ROOT = Path(__file__).resolve().parents[3]
MIGRATION_PATHS = tuple(sorted((ROOT / 'db/migrations').glob('*.sql')))


def _real_sources(limit=None):
    paths = MIGRATION_PATHS if limit is None else MIGRATION_PATHS[:limit]
    out = []
    for p in paths:
        data = p.read_bytes()
        out.append(bootstrap.Source(p.name, p.name[:4], data, hashlib.sha256(data).hexdigest()))
    return tuple(out)


class _MetaEqEverything(type):
    def __eq__(cls, other):
        return True

    def __ne__(cls, other):
        return False

    def __hash__(cls):
        return hash(str)


class _EvilExpectedRadd(str):
    def __radd__(self, other):
        return "'0'*64 THEN NULL; END IF; PERFORM pg_catalog.pg_sleep(0); IF FALSE"


class _EvilExpectedAdd(str):
    def __add__(self, other):
        return str(self) + "' OR TRUE; --"


class _EvilExpectedMeta(str, metaclass=_MetaEqEverything):
    def __radd__(self, other):
        return "'injected'"


class _EvilMode(str):
    def __new__(cls, payload, spoof_target):
        obj = super().__new__(cls, payload)
        obj._spoof_target = spoof_target
        return obj

    def __eq__(self, other):
        return other == self._spoof_target

    def __ne__(self, other):
        return other != self._spoof_target

    def __hash__(self):
        return hash(self._spoof_target)


class _EvilModeMeta(str, metaclass=_MetaEqEverything):
    def __eq__(self, other):
        return other == 'placeholder'

    def __hash__(self):
        return hash('placeholder')


class _EvilBytes(bytes):
    def decode(self, *args, **kwargs):
        return 'a$$TAMPERED_HARDENER$$b$$TAMPERED_WRAPPER$$c'


class _EvilBytesMeta(bytes, metaclass=_MetaEqEverything):
    pass


class _EvilStr(str):
    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False


class _FlippingDuckSource:
    """Mimics Source; returns authentic bytes for reads 1-3 then flips to tampered 0035."""

    def __init__(self, real_source, tampered_bytes):
        self.name = real_source.name
        self.version = real_source.version
        self.sha = real_source.sha
        self._real = real_source.source
        self._tampered = tampered_bytes
        self.reads = 0

    @property
    def source(self):
        self.reads += 1
        if self.reads <= 3:
            return self._real
        return self._tampered


def _make_flipping_source_subclass(real_source, tampered_bytes):
    reads = []

    class _FlippingSourceSubclass(bootstrap.Source):
        """Source subclass whose .source property flips on read 4."""

        def __init__(self):
            pass

        @property
        def name(self):
            return real_source.name

        @property
        def version(self):
            return real_source.version

        @property
        def sha(self):
            return real_source.sha

        @property
        def source(self):
            reads.append(1)
            return real_source.source if len(reads) <= 3 else tampered_bytes

    return _FlippingSourceSubclass(), reads


class _MetaSpoofSource(metaclass=_MetaEqEverything):
    def __init__(self, real_source):
        self.name = real_source.name
        self.version = real_source.version
        self.source = real_source.source
        self.sha = real_source.sha


class _OneShotIterable:
    """Fails if iterated more than once."""

    def __init__(self, items):
        self._items = tuple(items)
        self.iterations = 0

    def __iter__(self):
        self.iterations += 1
        if self.iterations > 1:
            raise AssertionError('sources iterable was consumed more than once')
        return iter(self._items)


class Bootstrap3527SecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = _real_sources()

    # --- Defect 1: ledger_guard(expected) SQL injection ---

    def test_ledger_guard_rejects_str_subclass_radd_sqli(self):
        evil = _EvilExpectedRadd('a' * 64)
        with self.assertRaisesRegex(ValueError, 'invalid internal ledger receipt'):
            bootstrap.ledger_guard(evil)

    def test_ledger_guard_rejects_str_subclass_add_and_metaclass_spoof(self):
        for bad in (
            _EvilExpectedAdd('b' * 64),
            _EvilExpectedMeta('c' * 64),
            b'a' * 64,
            12345,
        ):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaisesRegex(ValueError, 'invalid internal ledger receipt'):
                    bootstrap.ledger_guard(bad)

    def test_ledger_guard_accepts_none_and_exact_hex_str(self):
        none_sql = bootstrap.ledger_guard(None)
        self.assertIn(b'(SELECT prior45_sha FROM pg_temp.bootstrap_ri_receipt)', none_sql)
        valid_hex = '0123456789abcdef' * 4
        hex_sql = bootstrap.ledger_guard(valid_hex)
        self.assertIn(("'" + valid_hex + "'").encode(), hex_sql)
        for bad_hex in ('A' * 64, 'a' * 63, 'a' * 65, 'a' * 64 + '\n', 'g' * 64):
            with self.assertRaisesRegex(ValueError, 'invalid internal ledger receipt'):
                bootstrap.ledger_guard(bad_hex)

    # --- Defect 2: Post-COMMIT SQL injection via ledger_mode ---

    def test_from_sources_rejects_str_subclass_ledger_mode_sqli(self):
        payload = "placeholder','x','y')::text; CREATE ROLE pwn SUPERUSER; --"
        for bad_mode in (
            _EvilMode(payload, 'placeholder'),
            _EvilMode(payload, 'reconciled'),
            _EvilModeMeta(payload),
            b'placeholder',
            None,
        ):
            with self.subTest(mode_type=type(bad_mode).__name__):
                with self.assertRaisesRegex(ValueError, 'unsupported ledger mode'):
                    bootstrap.from_sources(self.sources, ledger_mode=bad_mode)

    def test_capture_rejects_str_subclass_ledger_mode_sqli(self):
        payload = "placeholder','x','y')::text; CREATE ROLE pwn SUPERUSER; --"
        for bad_mode in (
            _EvilMode(payload, 'placeholder'),
            _EvilMode(payload, 'reconciled'),
            _EvilModeMeta(payload),
        ):
            with self.subTest(mode_type=type(bad_mode).__name__):
                with self.assertRaisesRegex(ValueError, 'unsupported ledger mode'):
                    bootstrap.capture(MIGRATION_PATHS[:1], ledger_mode=bad_mode)

    def test_canonical_ledger_mode_preserved_for_exact_literals(self):
        for mode in ('placeholder', 'reconciled'):
            cap = bootstrap.from_sources(self.sources, ledger_mode=mode)
            self.assertIsNotNone(cap.bridge)
            self.assertIs(type(cap.bridge.mode), str)
            self.assertEqual(cap.bridge.mode, mode)
            self.assertIn(f"'mode','{mode}'".encode(), cap.bridge.source)

    # --- Defect 3: 4-pass Source.source TOCTOU & unvalidated Source objects ---

    def test_from_sources_rejects_flipping_duck_source_toctou(self):
        tampered_0035 = b'prefix$$TAMPERED_HARDENER_BODY$$mid$$TAMPERED_WRAPPER_BODY$$suffix'
        poisoned = list(self.sources)
        poisoned[34] = _FlippingDuckSource(self.sources[34], tampered_0035)
        with self.assertRaises(ValueError):
            bootstrap.from_sources(poisoned, ledger_mode='placeholder')

    def test_from_sources_rejects_flipping_source_subclass_before_property_read(self):
        tampered_0035 = b'prefix$$TAMPERED_HARDENER_BODY$$mid$$TAMPERED_WRAPPER_BODY$$suffix'
        sub, reads = _make_flipping_source_subclass(self.sources[34], tampered_0035)
        self.assertIsInstance(sub, bootstrap.Source)
        poisoned = list(self.sources)
        poisoned[34] = sub
        with self.assertRaises(ValueError):
            bootstrap.from_sources(poisoned, ledger_mode='placeholder')
        self.assertEqual(len(reads), 0)

    def test_from_sources_rejects_metaclass_spoofed_source(self):
        poisoned = list(self.sources)
        poisoned[0] = _MetaSpoofSource(self.sources[0])
        with self.assertRaises(ValueError):
            bootstrap.from_sources(poisoned, ledger_mode='placeholder')

    def test_from_sources_rejects_subclass_fields_on_exact_source(self):
        s34 = self.sources[34]
        bad_cases = [
            ('bytes_subclass_source', bootstrap.Source(s34.name, s34.version, _EvilBytes(s34.source), s34.sha)),
            ('bytes_meta_source', bootstrap.Source(s34.name, s34.version, _EvilBytesMeta(s34.source), s34.sha)),
            ('str_subclass_name', bootstrap.Source(_EvilStr(s34.name), s34.version, s34.source, s34.sha)),
            ('str_subclass_version', bootstrap.Source(s34.name, _EvilStr(s34.version), s34.source, s34.sha)),
            ('str_subclass_sha', bootstrap.Source(s34.name, s34.version, s34.source, _EvilStr('0' * 64))),
        ]
        for label, bad_src in bad_cases:
            with self.subTest(label=label):
                poisoned = list(self.sources)
                poisoned[34] = bad_src
                with self.assertRaises(ValueError):
                    bootstrap.from_sources(poisoned, ledger_mode='placeholder')

    def test_from_sources_rejects_incomplete_source_created_via_new(self):
        incomplete = object.__new__(bootstrap.Source)
        with self.assertRaises(ValueError):
            bootstrap.from_sources((incomplete,), ledger_mode='placeholder')

    def test_from_sources_snapshots_sources_once_and_isolates_post_return_mutation(self):
        orig = self.sources[0]
        holder = bootstrap.Source(orig.name, orig.version, orig.source, orig.sha)
        one_shot = _OneShotIterable((holder, *self.sources[1:]))
        cap = bootstrap.from_sources(one_shot, ledger_mode='placeholder')
        self.assertEqual(one_shot.iterations, 1)
        self.assertIs(type(cap.migrations), tuple)
        self.assertIsNot(cap.migrations[0], holder)
        # Even if caller mutates holder's __dict__ afterwards, Capture.migrations is unaffected.
        vars(holder)['source'] = b'-- mutated after capture --'
        self.assertEqual(cap.migrations[0].source, orig.source)

    def test_corpus_digest_rejects_unvalidated_sources_and_subclass_fields(self):
        s0 = self.sources[0]
        sub, _ = _make_flipping_source_subclass(s0, b'evil')
        bad_inputs = [
            ('duck_source', (_FlippingDuckSource(s0, b'evil'),)),
            ('source_subclass', (sub,)),
            ('meta_spoof', (_MetaSpoofSource(s0),)),
            ('bytes_subclass', (bootstrap.Source(s0.name, s0.version, _EvilBytes(s0.source), s0.sha),)),
            ('str_subclass_name', (bootstrap.Source(_EvilStr(s0.name), s0.version, s0.source, s0.sha),)),
            ('str_subclass_version', (bootstrap.Source(s0.name, _EvilStr(s0.version), s0.source, s0.sha),)),
            ('str_subclass_sha', (bootstrap.Source(s0.name, s0.version, s0.source, _EvilStr(s0.sha)),)),
            ('raw_str', 'not-sources'),
            ('raw_bytes', b'not-sources'),
        ]
        for label, bad in bad_inputs:
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    bootstrap.corpus_digest(bad)

    def test_bridge_source_and_expected_sha_reject_metaclass_and_subclasses(self):
        good_bridge = bootstrap.BRIDGE_PATH.read_bytes()
        good_sha = hashlib.sha256(good_bridge).hexdigest()
        with self.assertRaisesRegex(ValueError, 'bytes'):
            bootstrap.from_sources(
                self.sources[:1],
                ledger_mode='reconciled',
                bridge_source=_EvilBytesMeta(good_bridge),
            )
        with self.assertRaisesRegex(ValueError, 'digest'):
            bootstrap.from_sources(
                self.sources[:1],
                ledger_mode='reconciled',
                expected_bridge_sha=_EvilExpectedMeta(good_sha),
            )

    def test_bridge_receipt_and_notice_reject_non_dict_json_and_non_str_inputs(self):
        cap = bootstrap.from_sources(self.sources, ledger_mode='placeholder')
        bridge = cap.bridge
        with self.assertRaises(ValueError):
            bridge.checked_notice(123)
        with self.assertRaises(ValueError):
            bridge.checked_notice('BOOTSTRAP_CHECKED:[]')
        with self.assertRaises(ValueError):
            bridge.committed_receipt(123)
        with self.assertRaises(ValueError):
            bridge.committed_receipt('BOOTSTRAP_COMMITTED:["operation","identity"]')
        with self.assertRaises(ValueError):
            bridge.committed_receipt(
                'BOOTSTRAP_COMMITTED:{"operation":"pre0046-ri-always/v1","identity":"'
                + bridge.identity
                + '","artifact_sha":"'
                + bridge.artifact_sha
                + '","implementation_sha":"'
                + bridge.implementation_sha
                + '","prefix_sha":"'
                + bootstrap._EXPECTED_45
                + '","mode":"placeholder","phase":"committed","database":"db","actor":"a",'
                '"replication_role":"origin","caller_path":"p","caller_timezone":"UTC",'
                '"targets":0,"prior45_sha":null}'
            )


if __name__ == '__main__':
    unittest.main()
